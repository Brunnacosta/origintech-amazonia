
from pathlib import Path

from dotenv import load_dotenv


# ============================================================
# 1. CARREGAR CONFIGURAÇÕES
# ============================================================

load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app import create_app
from app.models import Lote, Oferta, Ordem


# ============================================================
# 2. INICIALIZAR A APLICAÇÃO
# ============================================================

app = create_app()


# ============================================================
# 3. CONSULTAR VÍNCULOS COMERCIAIS
# ============================================================

with app.app_context():

    lotes = Lote.query.order_by(Lote.id).all()

    print("\n=== DIAGNÓSTICO DE VÍNCULOS DOS LOTES ===")

    for lote in lotes:

        ofertas = Oferta.query.filter_by(
            lote_id=lote.id
        ).all()

        ordens = Ordem.query.filter_by(
            lote_id=lote.id
        ).all()

        print("\n----------------------------------------")
        print(f"Lote: {lote.codigo}")
        print(f"Ofertas vinculadas: {len(ofertas)}")
        print(f"Ordens vinculadas: {len(ordens)}")

        # Exibir ofertas
        for oferta in ofertas:
            print(
                f"  Oferta #{oferta.id} "
                f"| Status: {oferta.status}"
            )

        # Exibir ordens
        for ordem in ordens:
            print(
                f"  Ordem #{ordem.id} "
                f"| Tipo: {ordem.tipo} "
                f"| Status: {ordem.status}"
            )

        # Verificar a regra de exclusão
        if ofertas or ordens:
            print("🔒 Exclusão deve ser bloqueada.")
        else:
            print("🔓 Sem impedimento comercial à exclusão.")

    print("\n=== DIAGNÓSTICO CONCLUÍDO ===")
    print("Nenhum registro foi alterado ou excluído.")
