import os


class Config:

    # ============================================================
    # SEGURANÇA
    # ============================================================

    SECRET_KEY = os.environ["SECRET_KEY"]

    # ============================================================
    # BANCO DE DADOS
    # ============================================================

    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ============================================================
    # URL BASE DA APLICAÇÃO
    # ============================================================

    BASE_URL = os.getenv(
        "BASE_URL",
        "http://127.0.0.1:5000"
    )
