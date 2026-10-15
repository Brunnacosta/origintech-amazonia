from pathlib import Path
from dotenv import load_dotenv

# Carrega as configurações do arquivo .env
load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app import create_app

# Criação da aplicação
app = create_app()

# Execução do servidor
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
