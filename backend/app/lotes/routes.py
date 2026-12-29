
import io
import math
from decimal import Decimal

import qrcode

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    current_app,
    request,
    send_file,
)

from flask_login import login_required, current_user

from app.extensions import db
from app.models import (
    Lote,
    Propriedade,
    Oferta,
    Ordem
)
from app.lotes.forms import LoteForm, OfertaForm
from app.estoque import (
    calcular_saldo_disponivel,
    calcular_quantidade_reservada
)


lotes = Blueprint("lotes", __name__)


# ============================================================
# MEUS LOTES
# ============================================================

@lotes.route("/lotes")
@login_required
def meus_lotes():
    lotes_usuario = (
        Lote.query
        .join(Propriedade)
        .filter(Propriedade.produtor_id == current_user.id)
        .order_by(Lote.id.desc())
        .all()
    )

    return render_template(
        "meus_lotes.html",
        lotes=lotes_usuario,
    )


# ============================================================
# CADASTRAR LOTE
# ============================================================

@lotes.route("/lotes/novo", methods=["GET", "POST"])
@login_required
def novo_lote():
    form = LoteForm()

    propriedades = (
        Propriedade.query
        .filter_by(produtor_id=current_user.id)
        .order_by(Propriedade.nome)
        .all()
    )

    if not propriedades:
        flash(
            "Cadastre uma propriedade antes de registrar um lote.",
            "warning",
        )
        return redirect(url_for("auth.editar_propriedade"))

    if form.validate_on_submit():
        propriedade_id = request.form.get("propriedade_id")

        if not propriedade_id:
            flash("Selecione uma propriedade para o lote.", "warning")
            return render_template(
                "lote_form.html",
                form=form,
                usuario=current_user,
                propriedades=propriedades,
                propriedade_selecionada=None,
            )

        try:
            propriedade_id = int(propriedade_id)
        except (TypeError, ValueError):
            flash("A propriedade selecionada é inválida.", "danger")
            return render_template(
                "lote_form.html",
                form=form,
                usuario=current_user,
                propriedades=propriedades,
                propriedade_selecionada=None,
            )

        propriedade = Propriedade.query.filter_by(
            id=propriedade_id,
            produtor_id=current_user.id,
        ).first()

        if not propriedade:
            flash(
                "A propriedade selecionada não pertence ao seu cadastro.",
                "danger",
            )
            return render_template(
                "lote_form.html",
                form=form,
                usuario=current_user,
                propriedades=propriedades,
                propriedade_selecionada=None,
            )

        lote = Lote(
            codigo=form.codigo.data,
            data_colheita=form.data_colheita.data,
            quantidade_kg=form.quantidade_kg.data,
            fermentacao=form.fermentacao.data,
            secagem=form.secagem.data,
            umidade=form.umidade.data,
            sistema_producao=form.sistema_producao.data,
            propriedade_id=propriedade.id,
        )

        db.session.add(lote)
        db.session.commit()

        flash("Lote cadastrado com sucesso!", "success")
        return redirect(url_for("lotes.meus_lotes"))

    return render_template(
        "lote_form.html",
        form=form,
        usuario=current_user,
        propriedades=propriedades,
        propriedade_selecionada=None,
    )


# ============================================================
# DETALHES DO LOTE
# ============================================================

@lotes.route("/lotes/<int:lote_id>")
@login_required
def detalhes_lote(lote_id):
    lote = (
        Lote.query
        .join(Propriedade)
        .filter(
            Lote.id == lote_id,
            Propriedade.produtor_id == current_user.id,
        )
        .first_or_404()
    )

    return render_template("detalhes_lote.html", lote=lote)


# ============================================================
# EDITAR LOTE
# ============================================================

@lotes.route("/lotes/<int:lote_id>/editar", methods=["GET", "POST"])
@login_required
def editar_lote(lote_id):
    lote = (
        Lote.query
        .join(Propriedade)
        .filter(
            Lote.id == lote_id,
            Propriedade.produtor_id == current_user.id,
        )
        .first_or_404()
    )

    form = LoteForm(obj=lote)

    propriedades = (
        Propriedade.query
        .filter_by(produtor_id=current_user.id)
        .order_by(Propriedade.nome)
        .all()
    )

    if form.validate_on_submit():
        propriedade_id = request.form.get("propriedade_id")

        if not propriedade_id:
            flash("Selecione uma propriedade para o lote.", "warning")
            return render_template(
                "lote_form.html",
                form=form,
                usuario=current_user,
                propriedades=propriedades,
                lote=lote,
                propriedade_selecionada=lote.propriedade_id,
            )

        try:
            propriedade_id = int(propriedade_id)
        except (TypeError, ValueError):
            flash("A propriedade selecionada é inválida.", "danger")
            return render_template(
                "lote_form.html",
                form=form,
                usuario=current_user,
                propriedades=propriedades,
                lote=lote,
                propriedade_selecionada=lote.propriedade_id,
            )

        propriedade = Propriedade.query.filter_by(
            id=propriedade_id,
            produtor_id=current_user.id,
        ).first()

        if not propriedade:
            flash(
                "A propriedade selecionada não pertence ao seu cadastro.",
                "danger",
            )
            return render_template(
                "lote_form.html",
                form=form,
                usuario=current_user,
                propriedades=propriedades,
                lote=lote,
                propriedade_selecionada=lote.propriedade_id,
            )

        # ====================================================
        # PROTEÇÃO DO ESTOQUE DO LOTE
        # ====================================================

        # 1. Validar a nova quantidade
        nova_quantidade = Decimal(
            str(form.quantidade_kg.data)
        )

        if (
            not nova_quantidade.is_finite()
            or nova_quantidade <= 0
        ):
            flash(
                "Informe uma quantidade válida, maior que zero.",
                "warning"
            )

            return render_template(
                "lote_form.html",
                form=form,
                usuario=current_user,
                propriedades=propriedades,
                lote=lote,
                propriedade_selecionada=propriedade_id
            )

        # 2. Bloquear o lote durante a transação
        lote = (
            Lote.query
            .filter(Lote.id == lote_id)
            .populate_existing()
            .with_for_update()
            .first_or_404()
        )

        # 3. Revalidar a propriedade do produtor
        propriedade_atual = Propriedade.query.filter_by(
            id=lote.propriedade_id,
            produtor_id=current_user.id
        ).first()

        if propriedade_atual is None:
            db.session.rollback()

            flash(
                "Você não possui permissão para editar este lote.",
                "danger"
            )

            return redirect(url_for("lotes.meus_lotes"))

        # 4. Consultar as reservas existentes
        quantidade_reservada = calcular_quantidade_reservada(
            lote
        )

        # 5. Impedir redução indevida do estoque
        if nova_quantidade < quantidade_reservada:

            db.session.rollback()

            flash(
                f"Não é possível reduzir a quantidade do lote "
                f"para {nova_quantidade} kg. "
                f"Existem {quantidade_reservada} kg reservados "
                f"no Marketplace e na Bolsa do Cacau.",
                "warning"
            )

            return render_template(
                "lote_form.html",
                form=form,
                usuario=current_user,
                propriedades=propriedades,
                lote=lote,
                propriedade_selecionada=propriedade_id
            )



        lote.codigo = form.codigo.data
        lote.data_colheita = form.data_colheita.data
        lote.quantidade_kg = form.quantidade_kg.data
        lote.fermentacao = form.fermentacao.data
        lote.secagem = form.secagem.data
        lote.umidade = form.umidade.data
        lote.sistema_producao = form.sistema_producao.data
        lote.propriedade_id = propriedade.id

        db.session.commit()

        flash("Lote atualizado com sucesso!", "success")
        return redirect(
            url_for("lotes.detalhes_lote", lote_id=lote.id)
        )

    return render_template(
        "lote_form.html",
        form=form,
        usuario=current_user,
        propriedades=propriedades,
        lote=lote,
        propriedade_selecionada=lote.propriedade_id,
    )


# ============================================================
# PUBLICAR LOTE NO MERCADO
# ============================================================

@lotes.route(
    "/lotes/<int:lote_id>/oferta/nova",
    methods=["GET", "POST"],
)
@login_required
def nova_oferta(lote_id):

    if current_user.tipo != "produtor":
        flash(
            "A publicação de ofertas é exclusiva para produtores.",
            "warning",
        )
        return redirect(url_for("auth.dashboard"))

    # Verificar se o lote pertence ao produtor
    lote = (
        Lote.query
        .join(Propriedade)
        .filter(
            Lote.id == lote_id,
            Propriedade.produtor_id == current_user.id,
        )
        .first_or_404()
    )

    # Permitir apenas uma oferta ativa por lote
    oferta_ativa = Oferta.query.filter_by(
        lote_id=lote.id,
        status="ativa",
    ).first()

    if oferta_ativa:
        flash(
            "Este lote já possui uma oferta ativa no mercado.",
            "info",
        )
        return redirect(
            url_for("lotes.detalhes_lote", lote_id=lote.id)
        )

    form = OfertaForm()

    if form.validate_on_submit():
        quantidade = form.quantidade_disponivel_kg.data
        preco = form.preco_kg.data

        # Validar quantidade e preço
        if (
            quantidade is None
            or not math.isfinite(quantidade)
            or quantidade <= 0
            or preco is None
            or not math.isfinite(preco)
            or preco <= 0
        ):
            flash(
                "Informe quantidade e preço válidos, maiores que zero.",
                "warning",
            )
            return render_template(
                "oferta_form.html",
                form=form,
                lote=lote,
            )

        quantidade_decimal = Decimal(str(quantidade))

        try:
            # Bloqueio transacional do lote no PostgreSQL
            lote_bloqueado = (
                db.session.query(Lote)
                .filter(Lote.id == lote.id)
                .with_for_update()
                .one()
            )

            # Revalidar propriedade
            propriedade = (
                db.session.query(Propriedade)
                .filter(
                    Propriedade.id == lote_bloqueado.propriedade_id,
                    Propriedade.produtor_id == current_user.id,
                )
                .first()
            )

            if propriedade is None:
                db.session.rollback()
                flash(
                    "Você não possui permissão para publicar este lote.",
                    "danger",
                )
                return redirect(url_for("auth.dashboard"))

            # Revalidar oferta ativa
            oferta_existente = Oferta.query.filter_by(
                lote_id=lote_bloqueado.id,
                status="ativa",
            ).first()

            if oferta_existente:
                db.session.rollback()
                flash(
                    "Este lote já possui uma oferta ativa.",
                    "warning",
                )
                return redirect(
                    url_for(
                        "lotes.detalhes_lote",
                        lote_id=lote_bloqueado.id,
                    )
                )

            # Saldo disponível compartilhado com a bolsa
            saldo = calcular_saldo_disponivel(lote_bloqueado)

            if quantidade_decimal > saldo:
                db.session.rollback()
                flash(
                    f"Estoque insuficiente. "
                    f"Saldo disponível: {saldo} kg.",
                    "warning",
                )
                return render_template(
                    "oferta_form.html",
                    form=form,
                    lote=lote,
                )

            # Criar oferta
            oferta = Oferta(
                lote_id=lote_bloqueado.id,
                quantidade_disponivel_kg=quantidade_decimal,
                preco_kg=preco,
                status="ativa",
                observacoes=(
                    form.observacoes.data.strip()
                    if form.observacoes.data
                    else None
                ),
            )

            db.session.add(oferta)
            db.session.commit()

        except Exception:
            db.session.rollback()
            current_app.logger.exception(
                "Erro ao publicar oferta do lote %s",
                lote_id,
            )
            flash(
                "Não foi possível publicar a oferta. Tente novamente.",
                "danger",
            )
            return render_template(
                "oferta_form.html",
                form=form,
                lote=lote,
            ), 500

        flash(
            "Lote publicado no Mercado de Cacau com sucesso!",
            "success",
        )
        return redirect(
            url_for("lotes.detalhes_lote", lote_id=lote.id)
        )

    return render_template(
        "oferta_form.html",
        form=form,
        lote=lote,
    )


# ============================================================
# PAUSAR OFERTA
# ============================================================

@lotes.route(
    "/lotes/<int:lote_id>/oferta/pausar",
    methods=["POST"],
)
@login_required
def pausar_oferta(lote_id):

    if current_user.tipo != "produtor":
        flash(
            "Esta ação é exclusiva para produtores.",
            "warning",
        )
        return redirect(url_for("auth.dashboard"))

    lote = (
        Lote.query
        .join(Propriedade)
        .filter(
            Lote.id == lote_id,
            Propriedade.produtor_id == current_user.id,
        )
        .first_or_404()
    )

    oferta = Oferta.query.filter_by(
        lote_id=lote.id,
        status="ativa",
    ).first()

    if not oferta:
        flash(
            "Este lote não possui uma oferta ativa.",
            "info",
        )
        return redirect(
            url_for("lotes.detalhes_lote", lote_id=lote.id)
        )

    oferta.status = "pausada"
    db.session.commit()

    flash(
        "Oferta retirada temporariamente do mercado.",
        "success",
    )
    return redirect(
        url_for("lotes.detalhes_lote", lote_id=lote.id)
    )


# ============================================================
# EXCLUIR LOTE
# ============================================================


@lotes.route(
    "/lotes/<int:lote_id>/excluir",
    methods=["POST"],
)
@login_required
def excluir_lote(lote_id):

    # ========================================================
    # 1. BUSCAR E BLOQUEAR O LOTE DO PRODUTOR
    # ========================================================

    lote = (
        Lote.query
        .join(Propriedade)
        .filter(
            Lote.id == lote_id,
            Propriedade.produtor_id == current_user.id,
        )
        .populate_existing()
        .with_for_update(of=Lote)
        .first_or_404()
    )

    try:

        # ====================================================
        # 2. VERIFICAR OFERTAS VINCULADAS
        # ====================================================

        oferta_existente = Oferta.query.filter_by(
            lote_id=lote.id
        ).first()

        # ====================================================
        # 3. VERIFICAR ORDENS VINCULADAS
        # ====================================================

        ordem_existente = Ordem.query.filter_by(
            lote_id=lote.id
        ).first()

        # ====================================================
        # 4. PROTEGER O HISTÓRICO COMERCIAL
        # ====================================================

        if oferta_existente or ordem_existente:

            db.session.rollback()

            flash(
                "Não é possível excluir este lote, pois existem "
                "registros comerciais vinculados ao Marketplace "
                "ou à Bolsa do Cacau. O histórico deve ser preservado.",
                "warning"
            )

            return redirect(
                url_for("lotes.meus_lotes")
            )

        # ====================================================
        # 5. EXCLUIR LOTE SEM VÍNCULOS COMERCIAIS
        # ====================================================

        db.session.delete(lote)
        db.session.commit()

        flash(
            "Lote excluído com sucesso!",
            "success"
        )

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Erro ao excluir o lote %s",
            lote_id
        )

        flash(
            "Não foi possível excluir o lote. "
            "Tente novamente.",
            "danger"
        )

    return redirect(
        url_for("lotes.meus_lotes")
    )



# ============================================================
# TELA DO QR CODE
# ============================================================

@lotes.route("/lotes/<int:lote_id>/qrcode")
@login_required
def qrcode_lote(lote_id):

    lote = (
        Lote.query
        .join(Propriedade)
        .filter(
            Lote.id == lote_id,
            Propriedade.produtor_id == current_user.id,
        )
        .first_or_404()
    )

    return render_template("qrcode.html", lote=lote)


# ============================================================
# IMAGEM DO QR CODE
# ============================================================

@lotes.route("/lotes/<int:lote_id>/qrcode/imagem")
@login_required
def imagem_qrcode(lote_id):

    lote = (
        Lote.query
        .join(Propriedade)
        .filter(
            Lote.id == lote_id,
            Propriedade.produtor_id == current_user.id,
        )
        .first_or_404()
    )

    url_publica = (
        f"{current_app.config['BASE_URL']}"
        f"{url_for('lotes.lote_publico', codigo=lote.codigo)}"
    )

    imagem = qrcode.make(url_publica)
    arquivo = io.BytesIO()
    imagem.save(arquivo, format="PNG")
    arquivo.seek(0)

    return send_file(
        arquivo,
        mimetype="image/png",
    )


# ============================================================
# BAIXAR QR CODE
# ============================================================

@lotes.route("/lotes/<int:lote_id>/qrcode/download")
@login_required
def baixar_qrcode(lote_id):

    lote = (
        Lote.query
        .join(Propriedade)
        .filter(
            Lote.id == lote_id,
            Propriedade.produtor_id == current_user.id,
        )
        .first_or_404()
    )

    url_publica = (
        f"{current_app.config['BASE_URL']}"
        f"{url_for('lotes.lote_publico', codigo=lote.codigo)}"
    )

    imagem = qrcode.make(url_publica)
    arquivo = io.BytesIO()
    imagem.save(arquivo, format="PNG")
    arquivo.seek(0)

    return send_file(
        arquivo,
        mimetype="image/png",
        as_attachment=True,
        download_name=f"qrcode-{lote.codigo}.png",
    )


# ============================================================
# PÁGINA PÚBLICA DO LOTE
# ============================================================

@lotes.route("/lote/<codigo>")
def lote_publico(codigo):

    lote = Lote.query.filter_by(codigo=codigo).first()

    if not lote:
        return render_template(
            "lote_nao_encontrado.html",
            codigo=codigo,
        ), 404

    return render_template(
        "lote_publico.html",
        lote=lote,
    )
