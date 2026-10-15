
import math

from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    PasswordField,
    RadioField,
    FloatField,
    SubmitField,
    TextAreaField
)

from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    Optional,
    NumberRange,
    ValidationError
)


# ============================================================
# FORMULÁRIO DE CADASTRO
# ============================================================

class CadastroForm(FlaskForm):

    # ========================================================
    # DADOS DA CONTA
    # ========================================================

    nome = StringField(
        "Nome",
        validators=[
            DataRequired(),
            Length(min=3, max=150)
        ]
    )

    email = StringField(
        "E-mail",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    senha = PasswordField(
        "Senha",
        validators=[
            DataRequired(),
            Length(min=6)
        ]
    )

    # ========================================================
    # TIPO DE USUÁRIO
    # ========================================================

    tipo = RadioField(
        "Tipo",
        choices=[
            ("produtor", "Produtor"),
            ("comprador", "Comprador")
        ],
        default="produtor"
    )

    # ========================================================
    # DADOS DA PROPRIEDADE
    # ========================================================

    propriedade = StringField(
        "Nome da propriedade",
        validators=[
            Optional(),
            Length(max=150)
        ]
    )

    municipio = StringField(
        "Município",
        validators=[
            Optional(),
            Length(max=100)
        ]
    )

    vicinal = StringField(
        "Vicinal",
        validators=[
            Optional(),
            Length(max=150)
        ]
    )

    # ========================================================
    # LOCALIZAÇÃO GEOGRÁFICA
    # ========================================================

    latitude = FloatField(
        "Latitude",
        validators=[
            Optional()
        ]
    )

    longitude = FloatField(
        "Longitude",
        validators=[
            Optional()
        ]
    )

    # ========================================================
    # BOTÃO
    # ========================================================

    submit = SubmitField(
        "Criar Conta"
    )


# ============================================================
# FORMULÁRIO DE LOGIN
# ============================================================

class LoginForm(FlaskForm):

    email = StringField(
        "E-mail",
        validators=[
            DataRequired(),
            Email()
        ]
    )

    senha = PasswordField(
        "Senha",
        validators=[
            DataRequired()
        ]
    )

    submit = SubmitField(
        "Entrar"
    )


# ============================================================
# FORMULÁRIO DE INTERESSE DE COMPRA
# ============================================================

class InteresseCompraForm(FlaskForm):

    quantidade_desejada_kg = FloatField(
        "Quantidade desejada (kg)",
        validators=[
            DataRequired(
                message="Informe a quantidade desejada."
            ),
            NumberRange(
                min=0.01,
                message="A quantidade deve ser maior que zero."
            )
        ]
    )

    mensagem = TextAreaField(
        "Mensagem ao produtor",
        validators=[
            Optional(),
            Length(
                max=1000,
                message="A mensagem deve ter no máximo 1000 caracteres."
            )
        ]
    )

    submit = SubmitField(
        "Enviar interesse"
    )

    # ========================================================
    # VALIDAÇÃO ADICIONAL DA QUANTIDADE
    # ========================================================

    def validate_quantidade_desejada_kg(self, field):

        if field.data is None or not math.isfinite(field.data):

            raise ValidationError(
                "Informe uma quantidade numérica válida."
            )
