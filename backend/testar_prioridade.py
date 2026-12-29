
# ============================================================
# ORIGINTECH AMAZÔNIA
# TESTE DE PRIORIDADE POR PREÇO E HORÁRIO
# ============================================================

from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace


# ORDENS DE COMPRA FICTÍCIAS
compras = [
    SimpleNamespace(
        id=1,
        preco_limite_kg=Decimal("26.00"),
        criado_em=datetime(2026, 10, 23, 10, 0)
    ),
    SimpleNamespace(
        id=2,
        preco_limite_kg=Decimal("27.00"),
        criado_em=datetime(2026, 10, 23, 11, 0)
    ),
    SimpleNamespace(
        id=3,
        preco_limite_kg=Decimal("26.00"),
        criado_em=datetime(2026, 10, 23, 9, 0)
    )
]


# ORDENS DE VENDA FICTÍCIAS
vendas = [
    SimpleNamespace(
        id=4,
        preco_limite_kg=Decimal("25.50"),
        criado_em=datetime(2026, 10, 23, 9, 0)
    ),
    SimpleNamespace(
        id=5,
        preco_limite_kg=Decimal("25.00"),
        criado_em=datetime(2026, 10, 23, 12, 0)
    ),
    SimpleNamespace(
        id=6,
        preco_limite_kg=Decimal("25.50"),
        criado_em=datetime(2026, 10, 23, 8, 0)
    )
]


# COMPRAS: maior preço primeiro
compras_ordenadas = sorted(
    compras,
    key=lambda ordem: (
        -ordem.preco_limite_kg,
        ordem.criado_em,
        ordem.id
    )
)


# VENDAS: menor preço primeiro
vendas_ordenadas = sorted(
    vendas,
    key=lambda ordem: (
        ordem.preco_limite_kg,
        ordem.criado_em,
        ordem.id
    )
)

# VERIFICAR AUTOMATICAMENTE AS PRIORIDADES

assert [ordem.id for ordem in compras_ordenadas] == [2, 3, 1]

assert [ordem.id for ordem in vendas_ordenadas] == [5, 6, 4]

print("✅ Prioridades verificadas automaticamente!")

print("\n=== ORIGINTECH AMAZÔNIA ===")
print("TESTE DE PRIORIDADE DAS ORDENS")

print("\nLIVRO DE COMPRAS")

for ordem in compras_ordenadas:
    print(
        f"Compra #{ordem.id} | "
        f"R$ {ordem.preco_limite_kg:.2f} | "
        f"{ordem.criado_em:%H:%M}"
    )


print("\nLIVRO DE VENDAS")

for ordem in vendas_ordenadas:
    print(
        f"Venda #{ordem.id} | "
        f"R$ {ordem.preco_limite_kg:.2f} | "
        f"{ordem.criado_em:%H:%M}"
    )

print("\nNenhuma negociação foi executada.")
