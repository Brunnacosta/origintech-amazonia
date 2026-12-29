
# ============================================================
# ORIGINTECH AMAZÔNIA
# SIMULAÇÃO DE CRUZAMENTO DE VÁRIAS ORDENS
# ============================================================

from pathlib import Path
from decimal import Decimal
from datetime import datetime
from types import SimpleNamespace
from dotenv import load_dotenv

load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app.bolsa.simulador import simular_negociacao


# ORDENS FICTÍCIAS DE COMPRA

compras = [
    SimpleNamespace(
        id=2,
        tipo="compra",
        status="aberta",
        usuario_id=1,
        quantidade_restante_kg=Decimal("100"),
        preco_limite_kg=Decimal("27.00"),
        criado_em=datetime(2026, 10, 23, 11, 0)
    ),
    SimpleNamespace(
        id=3,
        tipo="compra",
        status="aberta",
        usuario_id=2,
        quantidade_restante_kg=Decimal("60"),
        preco_limite_kg=Decimal("26.00"),
        criado_em=datetime(2026, 10, 23, 9, 0)
    )
]


# ORDENS FICTÍCIAS DE VENDA

vendas = [
    SimpleNamespace(
        id=5,
        tipo="venda",
        status="aberta",
        usuario_id=3,
        quantidade_restante_kg=Decimal("50"),
        preco_limite_kg=Decimal("25.00"),
        criado_em=datetime(2026, 10, 23, 12, 0)
    ),
    SimpleNamespace(
        id=6,
        tipo="venda",
        status="aberta",
        usuario_id=4,
        quantidade_restante_kg=Decimal("80"),
        preco_limite_kg=Decimal("25.50"),
        criado_em=datetime(2026, 10, 23, 8, 0)
    )
]


# ORGANIZAR POR PRIORIDADE

compras.sort(
    key=lambda ordem: (
        -ordem.preco_limite_kg,
        ordem.criado_em,
        ordem.id
    )
)

vendas.sort(
    key=lambda ordem: (
        ordem.preco_limite_kg,
        ordem.criado_em,
        ordem.id
    )
)


print("\n=== ORIGINTECH AMAZÔNIA ===")
print("SIMULAÇÃO DE CRUZAMENTO DE ORDENS\n")


combinacoes = []
volume_potencial = Decimal("0")


# SIMULAR COMBINAÇÕES SEM USAR O BANCO

for compra in compras:

    for venda in vendas:

        # Ignorar ordens sem saldo
        if compra.quantidade_restante_kg <= 0:
            break

        if venda.quantidade_restante_kg <= 0:
            continue

        resultado = simular_negociacao(compra, venda)

        if not resultado["compativel"]:
            continue

        quantidade = resultado["quantidade_kg"]

        combinacoes.append(
            (compra.id, venda.id, quantidade)
        )

        volume_potencial += quantidade

        # Atualizar apenas os objetos fictícios
        compra.quantidade_restante_kg -= quantidade
        venda.quantidade_restante_kg -= quantidade

        print(
            f"Compra #{compra.id} x Venda #{venda.id}: "
            f"{quantidade} kg compatíveis"
        )


# CONFERIR OS RESULTADOS

assert combinacoes == [
    (2, 5, Decimal("50")),
    (2, 6, Decimal("50")),
    (3, 6, Decimal("30"))
]

assert volume_potencial == Decimal("130")
assert compras[1].quantidade_restante_kg == Decimal("30")

print(f"\nVolume potencial: {volume_potencial} kg")
print(
    "Saldo restante da Compra #3:",
    compras[1].quantidade_restante_kg,
    "kg"
)

print("\n✅ Simulação conferida com sucesso!")
print("Nenhuma negociação foi executada.")
