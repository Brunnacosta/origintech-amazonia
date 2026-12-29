
from pathlib import Path
from decimal import Decimal

from dotenv import load_dotenv


# ============================================================
# 1. CARREGAR CONFIGURAÇÕES DO AMBIENTE
# ============================================================

load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app import create_app
from app.models import Lote

from app.estoque import (
    calcular_quantidade_reservada,
    calcular_saldo_disponivel
)


# ============================================================
# 2. INICIALIZAR A APLICAÇÃO
# ============================================================

app = create_app()


# ============================================================
# 3. CONSULTAR E VALIDAR O ESTOQUE DOS LOTES
# ============================================================

with app.app_context():

    lotes = Lote.query.order_by(Lote.id).all()

    print("\n=== TESTE DE ESTOQUE INTEGRADO ===")

    if not lotes:
        print("Nenhum lote encontrado para testar.")

    for lote in lotes:

        quantidade_total = Decimal(str(lote.quantidade_kg))

        reservado = calcular_quantidade_reservada(lote)

        disponivel = calcular_saldo_disponivel(lote)

        print("\n----------------------------------------")
        print(f"Lote: {lote.codigo}")
        print(f"Quantidade total: {quantidade_total} kg")
        print(f"Quantidade reservada: {reservado} kg")
        print(f"Saldo disponível: {disponivel} kg")

        # Validar quantidades não negativas
        assert quantidade_total >= Decimal("0")
        assert reservado >= Decimal("0")
        assert disponivel >= Decimal("0")

        # Garantir que as reservas não ultrapassam o lote
        assert reservado <= quantidade_total, (
            f"Estoque inconsistente no lote {lote.codigo}"
        )

        # Validar a conservação das quantidades
        assert reservado + disponivel == quantidade_total

        print("✅ Estoque consistente!")

    if lotes:
        print("\n✅ Todos os lotes consultados foram validados!")

    print("Nenhuma alteração foi realizada no banco de dados.")
