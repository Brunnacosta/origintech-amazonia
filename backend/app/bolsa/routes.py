# ============================================================
# INDICADORES DE INTELIGÊNCIA DA BOLSA DO CACAU
# ============================================================

from app.bolsa.indicadores import (
    calcular_indicadores_mercado,
    calcular_indicadores_negociacao,
    preparar_ordens_validas,
    validar_identidade_ordens
)

import math
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    current_app
)

from flask_login import (
    login_required,
    current_user
)

from sqlalchemy import func

from app.extensions import db

from app.models import (
    Ordem,
    Execucao,
    Lote,
    Propriedade
)

from app.estoque import calcular_saldo_disponivel


# ============================================================
# BLUEPRINT DA BOLSA DO CACAU
# ============================================================

bolsa = Blueprint(
    "bolsa",
    __name__,
    url_prefix="/bolsa"
)


# ============================================================
# PAINEL DA BOLSA DO CACAU
# ============================================================

@bolsa.route("/")
@login_required
def painel():

    # Ordens de compra abertas ou parciais
    ordens_compra = (
        Ordem.query
        .filter(
            Ordem.tipo == "compra",
            Ordem.status.in_(["aberta", "parcial"]),
            Ordem.quantidade_restante_kg > 0
        )
        .order_by(
            Ordem.preco_limite_kg.desc(),
            Ordem.criado_em.asc(),
            Ordem.id.asc()
        )
        .all()
    )

    # Ordens de venda abertas ou parciais
    ordens_venda = (
        Ordem.query
        .filter(
            Ordem.tipo == "venda",
            Ordem.status.in_(["aberta", "parcial"]),
            Ordem.quantidade_restante_kg > 0
        )
        .order_by(
            Ordem.preco_limite_kg.asc(),
            Ordem.criado_em.asc(),
            Ordem.id.asc()
        )
        .all()
    )



    # ========================================================
    # INDICADORES DE INTELIGÊNCIA DA BOLSA
    # ========================================================

    # 1. Inicializar o controle de integridade

    erro_indicadores = False

    # --------------------------------------------------------
    # 2. Calcular os indicadores com proteção
    # --------------------------------------------------------

    try:

        # ----------------------------------------------------
        # 2.1 Validar a identidade global das ordens
        # ----------------------------------------------------

        validar_identidade_ordens(
            ordens_compra,
            ordens_venda
        )

        # ----------------------------------------------------
        # 2.2 Preparar as ordens válidas do mercado
        # ----------------------------------------------------

        compras_validas = preparar_ordens_validas(
            ordens_compra,
            "compra"
        )

        vendas_validas = preparar_ordens_validas(
            ordens_venda,
            "venda"
        )

        # ----------------------------------------------------
        # 2.3 Verificar se alguma ordem foi descartada
        # ----------------------------------------------------

        if (
            len(compras_validas) != len(ordens_compra)
            or len(vendas_validas) != len(ordens_venda)
        ):
            raise ValueError(
                "Ordens inválidas ou duplicadas "
                "identificadas no livro de ordens."
            )

        # ----------------------------------------------------
        # 2.4 Utilizar os mesmos dados em todo o painel
        # ----------------------------------------------------

        ordens_compra = compras_validas
        ordens_venda = vendas_validas

        # Calcular os indicadores de mercado



        indicadores_mercado = calcular_indicadores_mercado(
            ordens_compra,
            ordens_venda
        )

        # Calcular os indicadores de negociação potencial

        indicadores_negociacao = calcular_indicadores_negociacao(
            ordens_compra,
            ordens_venda
        )

        # Preservar a compatibilidade com o template atual

        melhor_compra = indicadores_mercado[
            "melhor_preco_compra"
        ]

        melhor_venda = indicadores_mercado[
            "melhor_preco_venda"
        ]

    # --------------------------------------------------------
    # 3. Tratar inconsistências identificadas
    # --------------------------------------------------------

    except ValueError as erro:

        # Registrar a inconsistência no log da aplicação

        current_app.logger.error(
            "Inconsistência nos indicadores da Bolsa: %s",
            erro
        )

        # Sinalizar a indisponibilidade dos indicadores

        erro_indicadores = True

        indicadores_mercado = None
        indicadores_negociacao = None

        melhor_compra = None
        melhor_venda = None

        # Informar o usuário sem expor detalhes internos

        flash(
            "Os indicadores da Bolsa estão temporariamente "
            "indisponíveis devido a uma inconsistência nos dados.",
            "warning"
        )

    volume_negociado = (
        db.session.query(
            func.coalesce(
                func.sum(Execucao.quantidade_kg),
                0
            )
        )
        .scalar()
    )

        # Enviar os dados do livro de ordens e os indicadores
    # de inteligência para o painel da Bolsa do Cacau

    # --------------------------------------------------------
    # Enviar os dados para o painel da Bolsa do Cacau
    # --------------------------------------------------------

    return render_template(
        "bolsa.html",
        ordens_compra=ordens_compra,
        ordens_venda=ordens_venda,
        melhor_compra=melhor_compra,
        melhor_venda=melhor_venda,
        volume_negociado=volume_negociado,
        indicadores_mercado=indicadores_mercado,
        indicadores_negociacao=indicadores_negociacao,
        erro_indicadores=erro_indicadores
    )


# ============================================================
# NOVA ORDEM DE VENDA
# ============================================================

@bolsa.route("/vender", methods=["GET", "POST"])
@login_required
def criar_ordem_venda():

    # Somente produtores
    if current_user.tipo != "produtor":
        flash(
            "Somente produtores podem criar ordens de venda.",
            "warning"
        )
        return redirect(url_for("bolsa.painel"))

    # Buscar lotes do produtor
    lotes = (
        Lote.query
        .join(
            Propriedade,
            Lote.propriedade_id == Propriedade.id
        )
        .filter(
            Propriedade.produtor_id == current_user.id
        )
        .order_by(Lote.id.asc())
        .all()
    )

    # Montar lista com saldos disponíveis
    def obter_lotes_disponiveis():
        return [
            {
                "id": lote.id,
                "codigo": lote.codigo,
                "quantidade_total": lote.quantidade_kg,
                "saldo_disponivel": calcular_saldo_disponivel(lote)
            }
            for lote in lotes
        ]

    if request.method == "POST":

        lote_id_texto = request.form.get("lote_id", "").strip()
        quantidade_texto = request.form.get("quantidade_kg", "").strip()
        preco_texto = request.form.get("preco_limite_kg", "").strip()

        # Validar lote selecionado
        try:
            lote_id = int(lote_id_texto)
        except (TypeError, ValueError):
            flash("Selecione um lote válido.", "warning")
            return render_template(
                "bolsa_vender.html",
                lotes=obter_lotes_disponiveis()
            ), 400

        # Validar quantidade e preço
        try:
            quantidade = Decimal(quantidade_texto)
            preco = Decimal(preco_texto)

            if (
                not quantidade.is_finite()
                or not preco.is_finite()
                or quantidade <= 0
                or preco <= 0
            ):
                raise ValueError("Valores inválidos")

        except (InvalidOperation, ValueError):
            flash(
                "Informe quantidade e preço válidos, maiores que zero.",
                "warning"
            )
            return render_template(
                "bolsa_vender.html",
                lotes=obter_lotes_disponiveis()
            ), 400

        # Verificar se o lote pertence ao produtor
        lote = (
            Lote.query
            .join(Propriedade)
            .filter(
                Lote.id == lote_id,
                Propriedade.produtor_id == current_user.id
            )
            .first()
        )

        if lote is None:
            flash(
                "Lote não encontrado ou não pertence ao produtor.",
                "danger"
            )
            return redirect(url_for("bolsa.criar_ordem_venda"))

        try:

            # Bloquear o lote no PostgreSQL
            lote_bloqueado = (
                db.session.query(Lote)
                .filter(Lote.id == lote_id)
                .with_for_update()
                .one()
            )

            # Revalidar propriedade após bloqueio
            propriedade = (
                db.session.query(Propriedade)
                .filter(
                    Propriedade.id == lote_bloqueado.propriedade_id,
                    Propriedade.produtor_id == current_user.id
                )
                .first()
            )

            if propriedade is None:
                db.session.rollback()
                flash(
                    "Você não possui permissão para vender este lote.",
                    "danger"
                )
                return redirect(url_for("bolsa.painel"))

            # Consultar saldo atualizado
            saldo = calcular_saldo_disponivel(lote_bloqueado)

            if quantidade > saldo:
                db.session.rollback()
                flash(
                    f"Estoque insuficiente. "
                    f"Saldo disponível: {saldo} kg.",
                    "warning"
                )
                return redirect(url_for("bolsa.criar_ordem_venda"))

            # Criar ordem de venda
            ordem = Ordem(
                usuario_id=current_user.id,
                lote_id=lote_bloqueado.id,
                tipo="venda",
                quantidade_kg=quantidade,
                quantidade_restante_kg=quantidade,
                preco_limite_kg=preco,
                status="aberta"
            )

            db.session.add(ordem)
            db.session.commit()

        except Exception:
            db.session.rollback()

            current_app.logger.exception(
                "Erro ao criar ordem de venda para lote %s",
                lote_id
            )

            flash(
                "Não foi possível publicar a ordem de venda.",
                "danger"
            )
            return redirect(url_for("bolsa.criar_ordem_venda"))

        flash(
            "Ordem de venda publicada na Bolsa do Cacau!",
            "success"
        )
        return redirect(url_for("bolsa.painel"))

    # GET: exibir formulário
    return render_template(
        "bolsa_vender.html",
        lotes=obter_lotes_disponiveis()
    )



# ============================================================
# NOVA ORDEM DE COMPRA
# ============================================================

@bolsa.route("/comprar", methods=["GET", "POST"])
@login_required
def criar_ordem_compra():

    # Somente compradores podem criar ordens de compra
    if current_user.tipo != "comprador":
        flash(
            "Somente compradores podem criar ordens de compra.",
            "warning"
        )
        return redirect(url_for("bolsa.painel"))

    if request.method == "POST":

        quantidade_texto = request.form.get(
            "quantidade_kg", ""
        ).strip()

        preco_texto = request.form.get(
            "preco_limite_kg", ""
        ).strip()

        # 1. Validar quantidade e preço
        try:
            quantidade = Decimal(quantidade_texto)
            preco = Decimal(preco_texto)

            if (
                not quantidade.is_finite()
                or not preco.is_finite()
                or quantidade <= 0
                or preco <= 0
            ):
                raise ValueError("Valores inválidos")

            # Limites dos campos Numeric no PostgreSQL
            if (
                quantidade > Decimal("99999999999.999")
                or preco > Decimal("9999999999.99")
            ):
                raise ValueError("Valores acima do limite")

            # Quantidade: até 3 casas decimais
            # Preço: até 2 casas decimais
            if (
                quantidade != quantidade.quantize(Decimal("0.001"))
                or preco != preco.quantize(Decimal("0.01"))
            ):
                raise ValueError("Precisão inválida")

        except (InvalidOperation, ValueError, ArithmeticError):
            flash(
                "Informe uma quantidade e um preço válidos, "
                "dentro dos limites permitidos.",
                "warning"
            )
            return render_template("bolsa_comprar.html"), 400

        # 2. Criar a ordem de compra
        try:
            ordem = Ordem(
                usuario_id=current_user.id,
                lote_id=None,
                tipo="compra",
                quantidade_kg=quantidade,
                quantidade_restante_kg=quantidade,
                preco_limite_kg=preco,
                status="aberta"
            )

            db.session.add(ordem)
            db.session.commit()

        except Exception:
            db.session.rollback()

            current_app.logger.exception(
                "Erro ao criar ordem de compra"
            )

            flash(
                "Não foi possível registrar a ordem de compra.",
                "danger"
            )
            return redirect(url_for("bolsa.criar_ordem_compra"))

        # 3. Confirmar o registro
        flash(
            "Ordem de compra registrada com sucesso!",
            "success"
        )

        return redirect(url_for("bolsa.painel"))

    # GET: exibir formulário
    return render_template("bolsa_comprar.html")


# ============================================================
# CANCELAR ORDEM DE COMPRA OU VENDA
# ============================================================

@bolsa.route("/ordens/<int:ordem_id>/cancelar", methods=["POST"])
@login_required
def cancelar_ordem(ordem_id):

    try:
        # Bloquear a ordem durante a operação
        ordem = (
            db.session.query(Ordem)
            .filter(Ordem.id == ordem_id)
            .with_for_update()
            .first()
        )

        # Verificar se a ordem existe
        if ordem is None:
            db.session.rollback()
            flash("Ordem não encontrada.", "warning")
            return redirect(url_for("bolsa.painel"))

        # Verificar se pertence ao usuário logado
        if ordem.usuario_id != current_user.id:
            db.session.rollback()
            flash(
                "Você não tem permissão para cancelar esta ordem.",
                "danger"
            )
            return redirect(url_for("bolsa.painel"))

        # Verificar se a ordem pode ser cancelada
        if ordem.status not in ("aberta", "parcial"):
            db.session.rollback()
            flash(
                "Esta ordem não pode mais ser cancelada.",
                "warning"
            )
            return redirect(url_for("bolsa.painel"))

        # Cancelar a quantidade ainda não executada
        ordem.status = "cancelada"

        db.session.commit()

    except Exception:
        db.session.rollback()

        current_app.logger.exception(
            "Erro ao cancelar a ordem %s",
            ordem_id
        )

        flash(
            "Não foi possível cancelar a ordem.",
            "danger"
        )
        return redirect(url_for("bolsa.painel"))

    flash(
        "Ordem cancelada com sucesso!",
        "success"
    )
    return redirect(url_for("bolsa.painel"))


# ============================================================
# MINHAS ORDENS
# ============================================================

@bolsa.route("/minhas-ordens")
@login_required
def minhas_ordens():

    # Buscar somente as ordens do usuário conectado
    ordens = (
        Ordem.query
        .filter(
            Ordem.usuario_id == current_user.id
        )
        .order_by(
            Ordem.criado_em.desc(),
            Ordem.id.desc()
        )
        .all()
    )

    return render_template(
        "bolsa_minhas_ordens.html",
        ordens=ordens
)
