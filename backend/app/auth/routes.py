from decimal import DecimalException

from flask import current_app

from app.dashboard.indicadores_produtor import (
    calcular_indicadores_producao,
    calcular_indicadores_estoque,
    calcular_indicadores_comerciais
)

from datetime import timezone
from zoneinfo import ZoneInfo
import math
from flask import jsonify

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    abort
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from app.auth.forms import (
    CadastroForm,
    LoginForm,
    InteresseCompraForm

)

from app.extensions import db, bcrypt

from app.models import (
    Usuario,
    Propriedade,
    Lote,
    Oferta,
    InteresseCompra,
    MensagemNegociacao
)


auth = Blueprint("auth", __name__)


# ============================================================
# FUNÇÃO AUXILIAR
# ============================================================

def obter_propriedade_principal():
    """
    Retorna a primeira propriedade cadastrada do usuário.

    Mantida temporariamente para compatibilidade durante
    a transição da arquitetura antiga para Propriedade.

    Se o usuário possui dados antigos armazenados em Usuario,
    cria automaticamente uma Propriedade com esses dados.
    """

    propriedade = (
        Propriedade.query
        .filter_by(produtor_id=current_user.id)
        .order_by(Propriedade.id)
        .first()
    )

    if propriedade:
        return propriedade

    # Migração temporária dos dados antigos
    if current_user.propriedade:

        propriedade = Propriedade(
            nome=current_user.propriedade,
            municipio=current_user.municipio,
            vicinal=current_user.vicinal,
            latitude=current_user.latitude,
            longitude=current_user.longitude,
            produtor_id=current_user.id
        )

        db.session.add(propriedade)
        db.session.commit()

        return propriedade

    return None


# ============================================================
# CADASTRO DE USUÁRIO / PRODUTOR
# ============================================================

@auth.route("/cadastro", methods=["GET", "POST"])
def cadastro():

    form = CadastroForm()

    if form.validate_on_submit():

        # Verifica e-mail existente
        usuario_existente = (
            Usuario.query
            .filter_by(email=form.email.data)
            .first()
        )

        if usuario_existente:

            flash(
                "Já existe um usuário com esse e-mail.",
                "danger"
            )

            return redirect(url_for("auth.cadastro"))

        # Cria hash da senha
        senha_hash = (
            bcrypt
            .generate_password_hash(form.senha.data)
            .decode("utf-8")
        )

        # Cria usuário
        usuario = Usuario(
            nome=form.nome.data,
            email=form.email.data,
            senha_hash=senha_hash,
            tipo=form.tipo.data
        )

        db.session.add(usuario)
        db.session.flush()

        # Cria primeira propriedade
        if form.propriedade.data:

            propriedade = Propriedade(
                nome=form.propriedade.data,
                municipio=form.municipio.data,
                vicinal=form.vicinal.data,
                latitude=form.latitude.data,
                longitude=form.longitude.data,
                produtor_id=usuario.id
            )

            db.session.add(propriedade)

        # Salva tudo
        db.session.commit()

        flash(
            "Conta criada com sucesso!",
            "success"
        )

        return redirect(url_for("auth.login"))

    return render_template(
        "cadastro.html",
        form=form
    )


# ============================================================
# LOGIN
# ============================================================

@auth.route("/login", methods=["GET", "POST"])
def login():

    form = LoginForm()

    if form.validate_on_submit():

        usuario = (
            Usuario.query
            .filter_by(email=form.email.data)
            .first()
        )

        if not usuario:

            flash(
                "E-mail ou senha incorretos.",
                "danger"
            )

            return redirect(url_for("auth.login"))

        senha_correta = bcrypt.check_password_hash(
            usuario.senha_hash,
            form.senha.data
        )

        if not senha_correta:

            flash(
                "E-mail ou senha incorretos.",
                "danger"
            )

            return redirect(url_for("auth.login"))

        login_user(usuario)

        flash(
            "Login realizado com sucesso!",
            "success"
        )

        return redirect(url_for("auth.dashboard"))

    return render_template(
        "login.html",
        form=form
    )


# ============================================================
# LOGOUT
# ============================================================

@auth.route("/logout")
def logout():

    logout_user()

    flash(
        "Você saiu da sua conta.",
        "success"
    )

    return redirect(url_for("auth.login"))


# ============================================================
# DASHBOARD
# ============================================================

@auth.route("/dashboard")
@login_required
def dashboard():

    if current_user.tipo == "comprador":
        return render_template("dashboard_comprador.html")

    if current_user.tipo != "produtor":
        abort(403)

    erro_indicadores = False

    try:
        producao = calcular_indicadores_producao(current_user.id)
        estoque = calcular_indicadores_estoque(current_user.id)
        comercial = calcular_indicadores_comerciais(current_user.id)

    except (ValueError, DecimalException) as erro:

        current_app.logger.error(
            "Inconsistência no dashboard do produtor %s: %s",
            current_user.id, erro
        )

        erro_indicadores = True
        producao = None
        estoque = None
        comercial = None

        flash(
            "Indicadores temporariamente indisponíveis.",
            "warning"
        )

    return render_template(
        "dashboard.html",
        indicadores_producao=producao,
        indicadores_estoque=estoque,
        indicadores_comerciais=comercial,
        erro_indicadores=erro_indicadores
    )


# ============================================================
# ENCONTRAR LOTES - ÁREA DO COMPRADOR
# ============================================================

@auth.route("/comprador/lotes")
@login_required
def encontrar_lotes():

    # Apenas compradores podem acessar esta área
    if current_user.tipo != "comprador":

        flash(
            "Esta área é exclusiva para compradores.",
            "warning"
        )

        return redirect(url_for("auth.dashboard"))

    # Buscar somente lotes com ofertas ativas
    lotes_disponiveis = (
        Lote.query
        .join(Propriedade)
        .join(
            Oferta,
            Oferta.lote_id == Lote.id
        )
        .filter(
            Oferta.status == "ativa"
        )
        .order_by(
            Lote.criado_em.desc()
        )
        .distinct()
        .all()
    )

    return render_template(
        "encontrar_lotes.html",
        lotes=lotes_disponiveis
    )


# ============================================================
# MINHAS PROPRIEDADES
# ============================================================

@auth.route("/propriedade")
@login_required
def minha_propriedade():

    # Converte dados antigos, quando necessário
    obter_propriedade_principal()

    # Busca todas as propriedades do produtor
    propriedades = (
        Propriedade.query
        .filter_by(produtor_id=current_user.id)
        .order_by(Propriedade.nome)
        .all()
    )

    return render_template(
        "minha_propriedade.html",
        usuario=current_user,
        propriedades=propriedades
    )


# ============================================================
# NOVA PROPRIEDADE
# ============================================================

@auth.route(
    "/propriedade/nova",
    methods=["GET", "POST"]
)
@login_required
def nova_propriedade():

    # GET
    if request.method == "GET":

        propriedade = Propriedade(
            nome="",
            produtor_id=current_user.id
        )

        return render_template(
            "editar_propriedade.html",
            usuario=current_user,
            propriedade=propriedade,
            nova_propriedade=True
        )

    # POST
    nome = (
        request.form.get("propriedade", "")
        .strip()
    )

    municipio = (
        request.form.get("municipio", "")
        .strip()
    )

    vicinal = (
        request.form.get("vicinal", "")
        .strip()
    )

    # Validação do nome
    if not nome:

        flash(
            "Informe o nome da propriedade.",
            "warning"
        )

        propriedade = Propriedade(
            nome="",
            produtor_id=current_user.id
        )

        propriedade.municipio = municipio
        propriedade.vicinal = vicinal

        return render_template(
            "editar_propriedade.html",
            usuario=current_user,
            propriedade=propriedade,
            nova_propriedade=True
        )

    # Cria a propriedade
    propriedade = Propriedade(
        nome=nome,
        municipio=municipio or None,
        vicinal=vicinal or None,
        produtor_id=current_user.id
    )

    db.session.add(propriedade)
    db.session.commit()

    flash(
        "Nova propriedade cadastrada com sucesso!",
        "success"
    )

    return redirect(
        url_for("auth.minha_propriedade")
    )


# ============================================================
# EDITAR PROPRIEDADE
# ============================================================

@auth.route(
    "/propriedade/<int:propriedade_id>/editar",
    methods=["GET", "POST"]
)
@login_required
def editar_propriedade(propriedade_id):

    # Buscar propriedade garantindo que pertence ao usuário
    propriedade = (
        Propriedade.query
        .filter_by(
            id=propriedade_id,
            produtor_id=current_user.id
        )
        .first_or_404()
    )

    # Salvar alterações
    if request.method == "POST":

        nome = (
            request.form.get("propriedade", "")
            .strip()
        )

        municipio = (
            request.form.get("municipio", "")
            .strip()
        )

        vicinal = (
            request.form.get("vicinal", "")
            .strip()
        )

        # Validação
        if not nome:

            flash(
                "O nome da propriedade é obrigatório.",
                "warning"
            )

            return render_template(
                "editar_propriedade.html",
                usuario=current_user,
                propriedade=propriedade,
                nova_propriedade=False
            )

        # Atualiza
        propriedade.nome = nome
        propriedade.municipio = municipio or None
        propriedade.vicinal = vicinal or None

        db.session.commit()

        flash(
            "Dados da propriedade atualizados com sucesso!",
            "success"
        )

        return redirect(
            url_for("auth.minha_propriedade")
        )

    # Exibir formulário
    return render_template(
        "editar_propriedade.html",
        usuario=current_user,
        propriedade=propriedade,
        nova_propriedade=False
    )


# ============================================================
# COMPATIBILIDADE COM ROTA ANTIGA
# ============================================================

@auth.route(
    "/propriedade/editar",
    methods=["GET", "POST"]
)
@login_required
def editar_propriedade_compatibilidade():

    propriedade = obter_propriedade_principal()

    if propriedade:

        return redirect(
            url_for(
                "auth.editar_propriedade",
                propriedade_id=propriedade.id
            )
        )

    return redirect(
        url_for("auth.nova_propriedade")
    )


# ============================================================
# ATUALIZAR LOCALIZAÇÃO
# ============================================================

@auth.route(
    "/propriedade/<int:propriedade_id>/localizacao",
    methods=["GET", "POST"]
)
@login_required
def atualizar_localizacao(propriedade_id):

    # Garantir que a propriedade pertence ao usuário
    propriedade = (
        Propriedade.query
        .filter_by(
            id=propriedade_id,
            produtor_id=current_user.id
        )
        .first_or_404()
    )

    # Receber localização
    if request.method == "POST":

        latitude = request.form.get("latitude")
        longitude = request.form.get("longitude")

        # Verifica valores
        if not latitude or not longitude:

            flash(
                "Não foi possível obter sua localização.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.atualizar_localizacao",
                    propriedade_id=propriedade.id
                )
            )

        # Converter coordenadas
        try:
            latitude = float(latitude)
            longitude = float(longitude)

        except (TypeError, ValueError):

            flash(
                "A localização recebida não é válida.",
                "danger"
            )

            return redirect(
                url_for(
                    "auth.atualizar_localizacao",
                    propriedade_id=propriedade.id
                )
            )

        # Salvar
        propriedade.latitude = latitude
        propriedade.longitude = longitude

        db.session.commit()

        flash(
            "Localização da propriedade atualizada com sucesso!",
            "success"
        )

        return redirect(
            url_for("auth.minha_propriedade")
        )

    # Exibir tela
    return render_template(
        "atualizar_localizacao.html",
        usuario=current_user,
        propriedade=propriedade
    )


# ============================================================
# COMPATIBILIDADE COM ROTA ANTIGA DE LOCALIZAÇÃO
# ============================================================

@auth.route(
    "/propriedade/localizacao",
    methods=["GET", "POST"]
)
@login_required
def atualizar_localizacao_compatibilidade():

    propriedade = obter_propriedade_principal()

    if propriedade:

        return redirect(
            url_for(
                "auth.atualizar_localizacao",
                propriedade_id=propriedade.id
            )
        )

    flash(
        "Cadastre uma propriedade antes de atualizar a localização.",
        "warning"
    )

    return redirect(
        url_for("auth.nova_propriedade")
    )


# ============================================================
# DEMONSTRAR INTERESSE EM UMA OFERTA
# ============================================================

@auth.route(
    "/comprador/oferta/<int:oferta_id>/interesse",
    methods=["GET", "POST"]
)
@login_required
def demonstrar_interesse(oferta_id):

    # Apenas compradores podem demonstrar interesse
    if current_user.tipo != "comprador":

        flash(
            "Esta funcionalidade é exclusiva para compradores.",
            "warning"
        )

        return redirect(url_for("auth.dashboard"))

    # Buscar a oferta
    oferta = Oferta.query.get_or_404(oferta_id)

    # Verificar se a oferta está ativa
    if oferta.status != "ativa":

        flash(
            "Esta oferta não está disponível no momento.",
            "warning"
        )

        return redirect(url_for("auth.encontrar_lotes"))

    # Criar formulário com proteção CSRF
    form = InteresseCompraForm()

    # Processar formulário validado
    if form.validate_on_submit():

        quantidade = form.quantidade_desejada_kg.data

        # Validar quantidade em relação à oferta
        if (
            not math.isfinite(quantidade)
            or quantidade <= 0
            or quantidade > oferta.quantidade_disponivel_kg
        ):

            flash(
                "A quantidade desejada deve ser maior que zero "
                "e não pode ultrapassar a quantidade anunciada.",
                "warning"
            )

        else:

            # Registrar interesse de compra
            interesse = InteresseCompra(
                comprador_id=current_user.id,
                oferta_id=oferta.id,
                quantidade_desejada_kg=quantidade,
                mensagem=(
                    form.mensagem.data.strip()
                    if form.mensagem.data
                    else None
                ),
                status="pendente"
            )

            db.session.add(interesse)
            db.session.commit()

            flash(
                "Seu interesse foi enviado com sucesso!",
                "success"
            )

            return redirect(
                url_for("auth.encontrar_lotes")
            )

    elif request.method == "POST":

        flash(
            "Não foi possível enviar o interesse. "
            "Confira os campos e tente novamente.",
            "danger"
        )

    # Exibir formulário
    return render_template(
        "demonstrar_interesse.html",
        oferta=oferta,
        form=form
    )


# ============================================================
# INTERESSES RECEBIDOS PELO PRODUTOR
# ============================================================

@auth.route("/produtor/interesses")
@login_required
def interesses_recebidos():

    if current_user.tipo != "produtor":
        flash(
            "Esta área é exclusiva para produtores.",
            "warning"
        )
        return redirect(url_for("auth.dashboard"))

    interesses = (
        InteresseCompra.query
        .join(Oferta, InteresseCompra.oferta_id == Oferta.id)
        .join(Lote, Oferta.lote_id == Lote.id)
        .join(Propriedade, Lote.propriedade_id == Propriedade.id)
        .filter(Propriedade.produtor_id == current_user.id)
        .order_by(InteresseCompra.id.desc())
        .all()
    )

    return render_template(
        "interesses_recebidos.html",
        interesses=interesses
    )


# ============================================================
# RESPONDER INTERESSE DE COMPRA
# ============================================================

@auth.route(
    "/produtor/interesse/<int:interesse_id>/responder",
    methods=["POST"]
)
@login_required
def responder_interesse(interesse_id):

    if current_user.tipo != "produtor":
        flash(
            "Esta ação é exclusiva para produtores.",
            "warning"
        )
        return redirect(url_for("auth.dashboard"))

    interesse = (
        InteresseCompra.query
        .join(Oferta, InteresseCompra.oferta_id == Oferta.id)
        .join(Lote, Oferta.lote_id == Lote.id)
        .join(Propriedade, Lote.propriedade_id == Propriedade.id)
        .filter(
            InteresseCompra.id == interesse_id,
            Propriedade.produtor_id == current_user.id
        )
        .first_or_404()
    )

    resposta = request.form.get("resposta", "").strip()

    if not resposta:
        flash(
            "Escreva uma resposta antes de enviar.",
            "warning"
        )
        return redirect(url_for("auth.interesses_recebidos"))

    if len(resposta) > 1000:
        flash(
            "A resposta deve ter no máximo 1000 caracteres.",
            "warning"
        )
        return redirect(url_for("auth.interesses_recebidos"))

    interesse.resposta_produtor = resposta
    interesse.status = "respondido"

    db.session.commit()

    flash(
        "Resposta enviada com sucesso!",
        "success"
    )

    return redirect(url_for("auth.interesses_recebidos"))


# ============================================================
# MEUS INTERESSES - ÁREA DO COMPRADOR
# ============================================================

@auth.route("/comprador/meus-interesses")
@login_required
def meus_interesses():

    # Apenas compradores podem acessar
    if current_user.tipo != "comprador":

        flash(
            "Esta área é exclusiva para compradores.",
            "warning"
        )

        return redirect(url_for("auth.dashboard"))

    # Buscar somente os interesses do comprador autenticado
    interesses = (
        InteresseCompra.query
        .filter_by(comprador_id=current_user.id)
        .order_by(InteresseCompra.id.desc())
        .all()
    )

    return render_template(
        "meus_interesses.html",
        interesses=interesses
    )


# ============================================================
# CHAT DE NEGOCIAÇÃO
# ============================================================

def usuario_participa_negociacao(interesse):
    """
    Verifica se o usuário autenticado é o comprador
    ou o produtor responsável pelo lote.
    """

    if current_user.tipo == "comprador":
        return interesse.comprador_id == current_user.id

    if current_user.tipo == "produtor":
        propriedade = interesse.oferta.lote.propriedade

        return (
            propriedade is not None
            and propriedade.produtor_id == current_user.id
        )

    return False


# ============================================================
# ABRIR CONVERSA
# ============================================================

@auth.route("/negociacao/<int:interesse_id>")
@login_required
def chat_negociacao(interesse_id):

    interesse = InteresseCompra.query.get_or_404(interesse_id)

    if not usuario_participa_negociacao(interesse):
        abort(403)

    mensagens = (
        MensagemNegociacao.query
        .filter_by(interesse_id=interesse.id)
        .order_by(
            MensagemNegociacao.criado_em.asc(),
            MensagemNegociacao.id.asc()
        )
        .all()
    )

    return render_template(
    "chat_negociacao.html",
    interesse=interesse,
    mensagens=mensagens,
    timezone_utc=timezone.utc,
    timezone_brasilia=ZoneInfo("America/Sao_Paulo")
    )


# ============================================================
# ENVIAR MENSAGEM
# ============================================================

@auth.route(
    "/negociacao/<int:interesse_id>/enviar",
    methods=["POST"]
)
@login_required
def enviar_mensagem_negociacao(interesse_id):

    interesse = InteresseCompra.query.get_or_404(interesse_id)

    if not usuario_participa_negociacao(interesse):
        abort(403)

    conteudo = request.form.get("conteudo", "").strip()

    if not conteudo:
        flash("Digite uma mensagem antes de enviar.", "warning")

        return redirect(
            url_for(
                "auth.chat_negociacao",
                interesse_id=interesse.id
            )
        )

    if len(conteudo) > 2000:
        flash(
            "A mensagem deve ter no máximo 2000 caracteres.",
            "warning"
        )

        return redirect(
            url_for(
                "auth.chat_negociacao",
                interesse_id=interesse.id
            )
        )

    mensagem = MensagemNegociacao(
        interesse_id=interesse.id,
        remetente_id=current_user.id,
        conteudo=conteudo
    )

    db.session.add(mensagem)
    db.session.commit()

    return redirect(
        url_for(
            "auth.chat_negociacao",
            interesse_id=interesse.id
        )
    )

# ============================================================
# CONSULTAR MENSAGENS DO CHAT
# ============================================================

@auth.route("/negociacao/<int:interesse_id>/mensagens")
@login_required
def consultar_mensagens_negociacao(interesse_id):

    interesse = InteresseCompra.query.get_or_404(interesse_id)

    # Somente comprador e produtor envolvidos podem consultar
    if not usuario_participa_negociacao(interesse):
        abort(403)

    mensagens = (
        MensagemNegociacao.query
        .filter_by(interesse_id=interesse.id)
        .order_by(
            MensagemNegociacao.criado_em.asc(),
            MensagemNegociacao.id.asc()
        )
        .all()
    )

    return jsonify({
        "mensagens": [
            {
                "id": mensagem.id,
                "remetente_id": mensagem.remetente_id,
                "remetente_nome": mensagem.remetente.nome,
                "conteudo": mensagem.conteudo,
                "criado_em": (
                    mensagem.criado_em
                    .replace(tzinfo=timezone.utc)
                    .astimezone(ZoneInfo("America/Sao_Paulo"))
                    .strftime("%d/%m/%Y %H:%M")
                )
            }
            for mensagem in mensagens
        ]
    })
