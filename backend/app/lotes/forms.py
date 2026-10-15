from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    DateField,
    FloatField,
    SelectField,
    SubmitField,
    DecimalField,
    TextAreaField
)

from wtforms.validators import (
    DataRequired,
    Optional,
    NumberRange
)


# ============================================================
# FORMULÁRIO DE LOTE
# ============================================================

class LoteForm(FlaskForm):

    codigo = StringField(
        "Código do lote",
        validators=[
            DataRequired()
        ]
    )

    data_colheita = DateField(
        "Data da colheita",
        validators=[
            DataRequired()
        ],
        format="%Y-%m-%d"
    )

    quantidade_kg = FloatField(
        "Quantidade (kg)",
        validators=[
            DataRequired(),
            NumberRange(
                min=0.1,
                message="Informe uma quantidade maior que zero."
            )
        ]
    )

    fermentacao = StringField(
        "Fermentação",
        validators=[
            DataRequired()
        ],
        description=(
            "Informe quantos dias o cacau ficou em fermentação."
        )
    )

    secagem = SelectField(
        "Método de secagem",
        choices=[
            ("Natural", "Natural"),
            ("Solar", "Solar"),
            ("Secador", "Secador"),
            ("Mista", "Mista"),
            ("Outro", "Outro")
        ],
        validators=[
            DataRequired()
        ]
    )

    umidade = FloatField(
        "Umidade (%)",
        validators=[
            Optional(),
            NumberRange(
                min=0,
                max=100,
                message="A umidade deve estar entre 0 e 100%."
            )
        ]
    )

    sistema_producao = SelectField(
        "Sistema de produção",
        choices=[
            ("Agroflorestal", "Agroflorestal"),
            ("Orgânico", "Orgânico"),
            ("Convencional", "Convencional"),
            ("Misto", "Misto"),
            ("Outro", "Outro")
        ],
        validators=[
            Optional()
        ]
    )

    submit = SubmitField(
        "Cadastrar lote"
    )


# ============================================================
# FORMULÁRIO DE OFERTA
# ============================================================

class OfertaForm(FlaskForm):

    quantidade_disponivel_kg = FloatField(
        "Quantidade disponível (kg)",
        validators=[
            DataRequired(),
            NumberRange(
                min=0.1,
                message="Informe uma quantidade maior que zero."
            )
        ]
    )

    preco_kg = DecimalField(
        "Preço por kg (R$)",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(
                min=0.01,
                message="Informe um preço maior que zero."
            )
        ]
    )

    observacoes = TextAreaField(
        "Observações comerciais",
        validators=[
            Optional()
        ]
    )

    submit = SubmitField(
        "Publicar no mercado"
    )