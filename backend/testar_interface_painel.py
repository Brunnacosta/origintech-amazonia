# ============================================================
# ORIGINTECH AMAZÔNIA
# TESTES DA INTERFACE DO PAINEL DA BOLSA
# ============================================================

from pathlib import Path
from decimal import Decimal
from types import SimpleNamespace
from dotenv import load_dotenv
from flask import render_template


# ============================================================
# 1. CONFIGURAR O AMBIENTE
# ============================================================

load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app import create_app

app = create_app()

app.config["TESTING"] = True


# ============================================================
# 2. CRIAR DADOS FICTÍCIOS
# ============================================================

usuario = SimpleNamespace(
    id=2,
    nome="Produtor Teste",
    tipo="produtor",
    is_authenticated=True,
    is_anonymous=False,
    is_active=True
)

compra = SimpleNamespace(
    id=4,
    usuario_id=5,
    tipo="compra",
    status="aberta",
    quantidade_restante_kg=Decimal("30.000"),
    preco_limite_kg=Decimal("26.00")
)

venda = SimpleNamespace(
    id=3,
    usuario_id=2,
    tipo="venda",
    status="aberta",
    quantidade_restante_kg=Decimal("20.000"),
    preco_limite_kg=Decimal("25.50")
)


# ============================================================
# 3. FUNÇÃO AUXILIAR DE RENDERIZAÇÃO
# ============================================================

def renderizar_painel(
    compras,
    vendas,
    melhor_compra=None,
    melhor_venda=None,
    erro=False
):
    """
    Renderiza o template real da Bolsa utilizando
    dados fictícios, sem consultar ou alterar ordens
    no PostgreSQL.
    """

    with app.test_request_context("/bolsa/"):

        return render_template(
            "bolsa.html",

            current_user=usuario,

            ordens_compra=compras,
            ordens_venda=vendas,

            melhor_compra=melhor_compra,
            melhor_venda=melhor_venda,

            volume_negociado=Decimal("0"),

            indicadores_mercado=None,
            indicadores_negociacao=None,

            erro_indicadores=erro
        )


# ============================================================
# 4. TESTE 1 - MERCADO NORMAL
# ============================================================

print("\nTESTE 1 - Interface do mercado normal")

html = renderizar_painel(
    compras=[compra],
    vendas=[venda],
    melhor_compra=Decimal("26.00"),
    melhor_venda=Decimal("25.50"),
    erro=False
)

assert "Livro de Compras" in html
assert "Livro de Vendas" in html

assert "Melhor ordem de compra" in html
assert "Melhor ordem de venda" in html

assert "R$ 26.00" in html
assert "R$ 25.50" in html

assert "30.000 kg" in html
assert "20.000 kg" in html

assert (
    "Indicadores temporariamente indisponíveis"
    not in html
)

print("OK - Indicadores exibidos")
print("OK - Livro de compras exibido")
print("OK - Livro de vendas exibido")
print("OK - Nenhum aviso indevido")


# ============================================================
# 5. TESTE 2 - MERCADO VAZIO
# ============================================================

print("\nTESTE 2 - Interface do mercado vazio")

html = renderizar_painel(
    compras=[],
    vendas=[],
    erro=False
)

assert (
    "Nenhuma ordem de compra disponível"
    in html
)

assert (
    "Nenhuma ordem de venda disponível"
    in html
)

assert (
    "Indicadores temporariamente indisponíveis"
    not in html
)

assert "Livro de Compras" in html
assert "Livro de Vendas" in html

print("OK - Mercado vazio reconhecido")
print("OK - Livros de ordens disponíveis")
print("OK - Nenhum alerta de inconsistência")


# ============================================================
# 6. TESTE 3 - MERCADO INCONSISTENTE
# ============================================================

print("\nTESTE 3 - Interface protegida")

# Enviar ordens mesmo com erro ativo.
# O template deverá impedir sua exibição.

html = renderizar_painel(
    compras=[compra],
    vendas=[venda],
    melhor_compra=Decimal("26.00"),
    melhor_venda=Decimal("25.50"),
    erro=True
)

assert (
    "Indicadores temporariamente indisponíveis"
    in html
)

assert "Livro de Compras" not in html
assert "Livro de Vendas" not in html

assert "Melhor ordem de compra" not in html
assert "Melhor ordem de venda" not in html

assert "R$ 26.00" not in html
assert "R$ 25.50" not in html

assert "30.000 kg" not in html
assert "20.000 kg" not in html

# Verificar se o formulário de cancelamento
# também foi ocultado.

assert 'name="csrf_token"' not in html or (
    "/bolsa/ordens/3/cancelar" not in html
)

assert "/bolsa/ordens/3/cancelar" not in html

print("OK - Aviso de inconsistência exibido")
print("OK - Indicadores ocultados")
print("OK - Livros de ordens ocultados")
print("OK - Cancelamento pelo livro ocultado")
print("OK - Dados inconsistentes não exibidos")


# ============================================================
# 7. RESULTADO FINAL
# ============================================================

print("\n" + "=" * 60)
print("RESULTADO FINAL - INTERFACE DA BOLSA")
print("=" * 60)

print("Todos os 3 testes foram aprovados!")
print("Renderização do template validada!")
print("Mercado vazio tratado corretamente!")
print("Proteção visual dos indicadores validada!")
print("Proteção visual dos livros de ordens validada!")
print("Nenhuma negociação executada!")

print("=" * 60)


# ============================================================
# FIM DOS TESTES
# ORIGINTECH AMAZÔNIA
# ============================================================
