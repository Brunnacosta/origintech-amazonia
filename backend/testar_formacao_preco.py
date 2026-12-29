
# ============================================================
# ORIGINTECH AMAZÔNIA
# TESTES DA FORMAÇÃO DO PREÇO
# ============================================================

from pathlib import Path
from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace

from dotenv import load_dotenv

# Carregar configurações antes de importar app
load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app.bolsa.formacao_preco import calcular_preco_execucao


# ============================================================
# TESTE 1 — VENDA CHEGOU PRIMEIRO
# ============================================================

compra = SimpleNamespace(
    id=4,
    preco_limite_kg=Decimal("26.00"),
    criado_em=datetime(2026, 11, 5, 11, 0)
)

venda = SimpleNamespace(
    id=3,
    preco_limite_kg=Decimal("25.50"),
    criado_em=datetime(2026, 11, 5, 10, 0)
)

preco = calcular_preco_execucao(compra, venda)

assert preco == Decimal("25.50")

print("✅ Teste 1: venda mais antiga — R$ 25,50/kg")


# ============================================================
# TESTE 2 — COMPRA CHEGOU PRIMEIRO
# ============================================================

compra.criado_em = datetime(2026, 11, 5, 9, 0)

preco = calcular_preco_execucao(compra, venda)

assert preco == Decimal("26.00")

print("✅ Teste 2: compra mais antiga — R$ 26,00/kg")


# ============================================================
# TESTE 3 — PREÇOS INCOMPATÍVEIS
# ============================================================

compra.preco_limite_kg = Decimal("24.00")

preco = calcular_preco_execucao(compra, venda)

assert preco is None

print("✅ Teste 3: preços incompatíveis — sem negociação")



# ============================================================
# TESTE 4 — EMPATE DE HORÁRIO
# ============================================================

# Criar ordens fictícias com horários iguais
compra_empate = SimpleNamespace(
    id=4,
    preco_limite_kg=Decimal("26.00"),
    criado_em=datetime(2026, 11, 5, 10, 0)
)

venda_empate = SimpleNamespace(
    id=3,
    preco_limite_kg=Decimal("25.50"),
    criado_em=datetime(2026, 11, 5, 10, 0)
)

preco = calcular_preco_execucao(
    compra_empate,
    venda_empate
)

# A venda tem ID menor, então define o preço
assert preco == Decimal("25.50")

print("✅ Teste 4: empate de horário resolvido pelo menor ID")





# ============================================================
# TESTES 5 A 9 — PREÇOS INVÁLIDOS
# ============================================================

valores_invalidos = [
    ("0.00", "preço zero"),
    ("-10.00", "preço negativo"),
    ("NaN", "valor NaN"),
    ("Infinity", "valor infinito"),
    ("abc", "texto inválido")
]

for numero, (valor, descricao) in enumerate(
    valores_invalidos,
    start=5
):

    # Criar ordens fictícias independentes
    compra_teste = SimpleNamespace(
        id=4,
        preco_limite_kg=valor,
        criado_em=datetime(2026, 11, 5, 11, 0)
    )

    venda_teste = SimpleNamespace(
        id=3,
        preco_limite_kg=Decimal("25.50"),
        criado_em=datetime(2026, 11, 5, 10, 0)
    )

    preco = calcular_preco_execucao(
        compra_teste,
        venda_teste
    )

    # Nenhum preço inválido pode ser aceito
    assert preco is None, (
        f"Falha no teste {numero}: {descricao}"
    )

    print(
        f"✅ Teste {numero}: {descricao} rejeitado"
    )

print("\n✅ Todos os 9 testes passaram!")
print("Nenhuma negociação foi executada.")
