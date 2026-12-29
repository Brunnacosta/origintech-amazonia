
from datetime import datetime

from flask_login import UserMixin

from app.extensions import db


# ============================================================
# USUÁRIO
# ============================================================

class Usuario(UserMixin, db.Model):

    __tablename__ = "usuarios"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    nome = db.Column(
        db.String(150),
        nullable=False
    )

    email = db.Column(
        db.String(150),
        unique=True,
        nullable=False,
        index=True
    )

    senha_hash = db.Column(
        db.String(255),
        nullable=False
    )

    tipo = db.Column(
        db.String(20),
        nullable=False,
        default="produtor"
    )

    # ========================================================
    # CAMPOS LEGADOS
    # ========================================================
    #
    # Mantidos temporariamente durante a transição da estrutura
    # antiga para a estrutura baseada em Propriedade.
    # ========================================================

    propriedade = db.Column(
        db.String(150),
        nullable=True
    )

    municipio = db.Column(
        db.String(100),
        nullable=True
    )

    vicinal = db.Column(
        db.String(150),
        nullable=True
    )

    latitude = db.Column(
        db.Float,
        nullable=True
    )

    longitude = db.Column(
        db.Float,
        nullable=True
    )

    # ========================================================
    # RELACIONAMENTO COM PROPRIEDADES
    # ========================================================

    propriedades = db.relationship(
        "Propriedade",
        back_populates="produtor",
        passive_deletes="all"
    )

    # ========================================================
    # STATUS / DATA
    # ========================================================

    ativo = db.Column(
        db.Boolean,
        default=True
    )

    criado_em = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<Usuario {self.nome}>"


# ============================================================
# PROPRIEDADE
# ============================================================

class Propriedade(db.Model):

    __tablename__ = "propriedades"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    nome = db.Column(
        db.String(150),
        nullable=False
    )

    municipio = db.Column(
        db.String(100),
        nullable=True
    )

    vicinal = db.Column(
        db.String(150),
        nullable=True
    )

    latitude = db.Column(
        db.Float,
        nullable=True
    )

    longitude = db.Column(
        db.Float,
        nullable=True
    )

    # ========================================================
    # PRODUTOR
    # ========================================================

    produtor_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False
    )

    produtor = db.relationship(
        "Usuario",
        back_populates="propriedades"
    )

    # ========================================================
    # LOTES
    # ========================================================

    lotes = db.relationship(
        "Lote",
        back_populates="propriedade",
        passive_deletes="all"

    )

    # ========================================================
    # DATA
    # ========================================================

    criado_em = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<Propriedade {self.nome}>"


# ============================================================
# LOTE
# ============================================================

class Lote(db.Model):

    __tablename__ = "lotes"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # ========================================================
    # IDENTIDADE
    # ========================================================

    codigo = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    # ========================================================
    # PRODUÇÃO
    # ========================================================

    data_colheita = db.Column(
        db.Date,
        nullable=False
    )

    quantidade_kg = db.Column(
        db.Float,
        nullable=False
    )

    fermentacao = db.Column(
        db.String(100),
        nullable=False
    )

    secagem = db.Column(
        db.String(100),
        nullable=False
    )

    # ========================================================
    # QUALIDADE
    # ========================================================

    umidade = db.Column(
        db.Float,
        nullable=True
    )

    sistema_producao = db.Column(
        db.String(100),
        nullable=True
    )

    # ========================================================
    # PROPRIEDADE DE ORIGEM
    # ========================================================

    propriedade_id = db.Column(
        db.Integer,
        db.ForeignKey("propriedades.id"),
        nullable=False
    )

    propriedade = db.relationship(
        "Propriedade",
        back_populates="lotes"
    )

    # ========================================================
    # OFERTAS COMERCIAIS
    # ========================================================
    #
    # Um lote pode ter mais de uma oferta ao longo do tempo.
    #
    # Exemplo:
    #
    # Oferta 1 -> encerrada
    # Oferta 2 -> ativa
    #
    # Mantemos o histórico sem apagar ofertas anteriores.
    # ========================================================

    ofertas = db.relationship(
        "Oferta",
        back_populates="lote",
        passive_deletes="all"
    )

    # ========================================================
    # DATA
    # ========================================================

    criado_em = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<Lote {self.codigo}>"


# ============================================================
# OFERTA
# ============================================================

class Oferta(db.Model):

    __tablename__ = "ofertas"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # ========================================================
    # LOTE
    # ========================================================

    lote_id = db.Column(
        db.Integer,
        db.ForeignKey("lotes.id"),
        nullable=False,
        index=True
    )

    lote = db.relationship(
        "Lote",
        back_populates="ofertas"
    )

    # ========================================================
    # QUANTIDADE DISPONÍVEL
    # ========================================================

    quantidade_disponivel_kg = db.Column(
        db.Float,
        nullable=False
    )

    # ========================================================
    # PREÇO
    # ========================================================
    #
    # Numeric evita imprecisões comuns de ponto flutuante
    # em valores monetários.
    # ========================================================

    preco_kg = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    # ========================================================
    # STATUS
    # ========================================================
    #
    # ativa     -> aparece no mercado
    # pausada   -> temporariamente fora do mercado
    # encerrada -> oferta finalizada
    # vendida   -> quantidade comercializada
    # ========================================================

    status = db.Column(
        db.String(20),
        nullable=False,
        default="ativa",
        index=True
    )

    # ========================================================
    # OBSERVAÇÕES
    # ========================================================

    observacoes = db.Column(
        db.Text,
        nullable=True
    )

    # ========================================================
    # DATAS
    # ========================================================

    criado_em = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    atualizado_em = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    def __repr__(self):
        return f"<Oferta {self.id} - {self.lote.codigo}>"


# ============================================================
# INTERESSE DE COMPRA
# ============================================================
#
# Registra o interesse de um comprador em uma oferta.
#
# Não representa uma venda concluída.
# Não reserva automaticamente a quantidade anunciada.
# ============================================================

class InteresseCompra(db.Model):

    __tablename__ = "interesses_compra"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # ========================================================
    # COMPRADOR
    # ========================================================

    comprador_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False,
        index=True
    )

    comprador = db.relationship(
        "Usuario",
        backref=db.backref(
            "interesses_compra",
            lazy=True,
             passive_deletes="all"
        )
    )

    # ========================================================
    # OFERTA
    # ========================================================

    oferta_id = db.Column(
        db.Integer,
        db.ForeignKey("ofertas.id"),
        nullable=False,
        index=True
    )

    oferta = db.relationship(
        "Oferta",
        backref=db.backref(
            "interesses_compra",
            lazy=True
        )
    )

    # ========================================================
    # QUANTIDADE DESEJADA
    # ========================================================

    quantidade_desejada_kg = db.Column(
        db.Float,
        nullable=False
    )

    # ========================================================
    # MENSAGEM DO COMPRADOR
    # ========================================================

    mensagem = db.Column(
        db.Text,
        nullable=True
    )

    # ========================================================
    # STATUS
    # ========================================================
    #
    # pendente   -> aguardando análise do produtor
    # respondido -> produtor respondeu
    # recusado   -> produtor recusou
    # cancelado  -> comprador cancelou
    # ========================================================

    status = db.Column(
        db.String(20),
        nullable=False,
        default="pendente",
        index=True
    )

    # ========================================================
    # RESPOSTA DO PRODUTOR
    # ========================================================

    resposta_produtor = db.Column(
        db.Text,
        nullable=True
    )

    # ========================================================
    # DATAS
    # ========================================================

    criado_em = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    atualizado_em = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    def __repr__(self):
        return (
            f"<InteresseCompra {self.id} "
            f"- comprador {self.comprador_id} "
            f"- oferta {self.oferta_id}>"
        )


# ============================================================
# MENSAGENS DE NEGOCIAÇÃO
# ============================================================
#
# Cada mensagem pertence a um interesse de compra.
#
# O comprador e o produtor podem trocar mensagens
# durante a negociação.
#
# O chat não confirma uma venda e não reserva estoque.
# ============================================================

class MensagemNegociacao(db.Model):

    __tablename__ = "mensagens_negociacao"

    # ========================================================
    # IDENTIFICADOR
    # ========================================================

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # ========================================================
    # INTERESSE DE COMPRA
    # ========================================================

    interesse_id = db.Column(
        db.Integer,
        db.ForeignKey("interesses_compra.id"),
        nullable=False,
        index=True
    )

    interesse = db.relationship(
        "InteresseCompra",
        backref=db.backref(
            "mensagens_negociacao",
            lazy=True,
            order_by="MensagemNegociacao.criado_em"
        )
    )

    # ========================================================
    # REMETENTE
    # ========================================================

    remetente_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False,
        index=True
    )

    remetente = db.relationship(
        "Usuario",
        backref=db.backref(
            "mensagens_enviadas",
            lazy=True,
            passive_deletes="all"
        )

    )


    # ========================================================
    # CONTEÚDO
    # ========================================================

    conteudo = db.Column(
        db.Text,
        nullable=False
    )

    # ========================================================
    # DATA
    # ========================================================

    criado_em = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
        index=True
    )

    # ========================================================
    # REPRESENTAÇÃO
    # ========================================================

    def __repr__(self):
        return (
            f"<MensagemNegociacao {self.id} "
            f"- interesse {self.interesse_id} "
            f"- remetente {self.remetente_id}>"
        )


class Ordem(db.Model):
    __tablename__ = "ordens"

    id = db.Column(db.Integer, primary_key=True)

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False,
        index=True
    )

    lote_id = db.Column(
        db.Integer,
        db.ForeignKey("lotes.id"),
        nullable=True,
        index=True
    )

    tipo = db.Column(db.String(10), nullable=False)
    # compra ou venda

    quantidade_kg = db.Column(db.Numeric(14, 3), nullable=False)
    quantidade_restante_kg = db.Column(db.Numeric(14, 3), nullable=False)
    preco_limite_kg = db.Column(db.Numeric(12, 2), nullable=False)

    status = db.Column(
        db.String(20),
        nullable=False,
        default="aberta",
        index=True
    )

    criado_em = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    atualizado_em = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    usuario = db.relationship("Usuario")
    lote = db.relationship("Lote")

    __table_args__ = (
        db.CheckConstraint(
            "tipo IN ('compra', 'venda')",
            name="ck_ordem_tipo"
        ),
        db.CheckConstraint(
            "quantidade_kg > 0",
            name="ck_ordem_quantidade"
        ),
        db.CheckConstraint(
            "quantidade_restante_kg >= 0 "
            "AND quantidade_restante_kg <= quantidade_kg",
            name="ck_ordem_saldo"
        ),
        db.CheckConstraint(
            "preco_limite_kg > 0",
            name="ck_ordem_preco"
        ),
        db.CheckConstraint(
            "tipo = 'compra' OR lote_id IS NOT NULL",
            name="ck_ordem_venda_lote"
        ),
        db.CheckConstraint(
            "status IN ('aberta', 'parcial', 'executada', 'cancelada')",
            name="ck_ordem_status"
        ),
    )


class Execucao(db.Model):
    __tablename__ = "execucoes"

    id = db.Column(db.Integer, primary_key=True)

    ordem_compra_id = db.Column(
        db.Integer,
        db.ForeignKey("ordens.id"),
        nullable=False,
        index=True
    )

    ordem_venda_id = db.Column(
        db.Integer,
        db.ForeignKey("ordens.id"),
        nullable=False,
        index=True
    )

    quantidade_kg = db.Column(db.Numeric(14, 3), nullable=False)
    preco_kg = db.Column(db.Numeric(12, 2), nullable=False)

    criado_em = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    ordem_compra = db.relationship(
        "Ordem",
        foreign_keys=[ordem_compra_id]
    )

    ordem_venda = db.relationship(
        "Ordem",
        foreign_keys=[ordem_venda_id]
    )

    __table_args__ = (
        db.CheckConstraint(
            "quantidade_kg > 0",
            name="ck_execucao_quantidade"
        ),
        db.CheckConstraint(
            "preco_kg > 0",
            name="ck_execucao_preco"
        ),
        db.CheckConstraint(
            "ordem_compra_id <> ordem_venda_id",
            name="ck_execucao_ordens_distintas"
        ),
    )
