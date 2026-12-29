
# ============================================================
# ORIGINTECH AMAZÔNIA
# TESTE DO SIMULADOR DE NEGOCIAÇÃO
# ============================================================


from pathlib import Path
from types import SimpleNamespace
from dotenv import load_dotenv

# Carregar as configurações do projeto
# antes de importar qualquer módulo de app
load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app.bolsa.simulador import simular_negociacao



# Criar uma ordem de compra fictícia
compra = SimpleNamespace(
    tipo="compra",
    status="aberta",
    usuario_id=1,
    quantidade_restante_kg="100",
    preco_limite_kg="26.00"
)

# Criar uma ordem de venda fictícia
venda = SimpleNamespace(
    tipo="venda",
    status="parcial",
    usuario_id=2,
    quantidade_restante_kg="20",
    preco_limite_kg="25.50"
)


# Executar o simulador
resultado = simular_negociacao(compra, venda)


# Mostrar o resultado
print("\n=== ORIGINTECH AMAZÔNIA ===")
print("SIMULAÇÃO DE NEGOCIAÇÃO\n")

print("Compatível:", resultado["compativel"])
print("Motivo:", resultado["motivo"])

if resultado["compativel"]:
    print("Quantidade potencial:", resultado["quantidade_kg"], "kg")
    print("Preço máximo de compra: R$", resultado["preco_maximo_compra"])
    print("Preço mínimo de venda: R$", resultado["preco_minimo_venda"])

print("\nNenhuma negociação foi executada.")
