
# ============================================================
# ORIGINTECH AMAZÔNIA
# TESTES AUTOMATIZADOS DO SIMULADOR
# ============================================================

from pathlib import Path
from types import SimpleNamespace
from dotenv import load_dotenv

# Carregar configurações antes de importar app
load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app.bolsa.simulador import simular_negociacao


def criar_ordens():
    """Cria duas ordens fictícias para cada teste."""

    compra = SimpleNamespace(
        tipo="compra",
        status="aberta",
        usuario_id=1,
        quantidade_restante_kg="100",
        preco_limite_kg="26.00"
    )

    venda = SimpleNamespace(
        tipo="venda",
        status="aberta",
        usuario_id=2,
        quantidade_restante_kg="50",
        preco_limite_kg="25.50"
    )

    return compra, venda


# TESTE 1: Preços compatíveis
compra, venda = criar_ordens()
resultado = simular_negociacao(compra, venda)
assert resultado["compativel"] is True
assert resultado["quantidade_kg"] == 50
print("✅ Teste 1: preços compatíveis")


# TESTE 2: Preços incompatíveis
compra, venda = criar_ordens()
venda.preco_limite_kg = "27.00"
resultado = simular_negociacao(compra, venda)
assert resultado["compativel"] is False
print("✅ Teste 2: preços incompatíveis")


# TESTE 3: Mesmo usuário
compra, venda = criar_ordens()
venda.usuario_id = compra.usuario_id
resultado = simular_negociacao(compra, venda)
assert resultado["compativel"] is False
print("✅ Teste 3: negociação consigo mesmo")


# TESTE 4: Ordem cancelada
compra, venda = criar_ordens()
venda.status = "cancelada"
resultado = simular_negociacao(compra, venda)
assert resultado["compativel"] is False
print("✅ Teste 4: ordem cancelada")


# TESTE 5: Quantidade zero
compra, venda = criar_ordens()
venda.quantidade_restante_kg = "0"
resultado = simular_negociacao(compra, venda)
assert resultado["compativel"] is False
print("✅ Teste 5: quantidade zero")


# TESTE 6: Ordem parcial
compra, venda = criar_ordens()
venda.status = "parcial"
venda.quantidade_restante_kg = "20"
resultado = simular_negociacao(compra, venda)
assert resultado["compativel"] is True
assert resultado["quantidade_kg"] == 20
print("✅ Teste 6: ordem parcialmente atendida")


print("\nTodos os 6 testes passaram!")
print("Nenhuma negociação foi executada.")
