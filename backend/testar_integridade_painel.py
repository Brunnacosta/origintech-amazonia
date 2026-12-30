# ============================================================
# ORIGINTECH AMAZÔNIA
# TESTES DE INTEGRIDADE DO PAINEL DA BOLSA DO CACAU
# ============================================================

from pathlib import Path
from decimal import Decimal
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch, MagicMock
from dotenv import load_dotenv
from importlib import import_module


# ============================================================
# 1. CONFIGURAR O AMBIENTE
# ============================================================

load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app import create_app
from app.extensions import db
from app.models import Ordem

rotas_bolsa = import_module("app.bolsa.routes")

app = create_app()

app.config["TESTING"] = True


# ============================================================
# 2. CRIAR ORDENS FICTÍCIAS
# ============================================================

compra = SimpleNamespace(
    id=4,
    usuario_id=5,
    tipo="compra",
    status="aberta",
    lote_id=None,
    quantidade_restante_kg=Decimal("30.000"),
    preco_limite_kg=Decimal("26.00"),
    criado_em=datetime(2026, 12, 29, 10, 0)
)

venda = SimpleNamespace(
    id=3,
    usuario_id=2,
    tipo="venda",
    status="aberta",
    lote_id=1,
    quantidade_restante_kg=Decimal("20.000"),
    preco_limite_kg=Decimal("25.50"),
    criado_em=datetime(2026, 12, 29, 9, 0)
)


# ============================================================
# 3. CRIAR FUNÇÃO AUXILIAR DE TESTE
# ============================================================

def testar_painel(compras, vendas):
    """
    Executa a lógica do painel com consultas simuladas,
    sem gravar informações no PostgreSQL.
    """

    with app.test_request_context("/bolsa/"):

        # ----------------------------------------------------
        # 1. Simular as consultas de compra e venda
        # ----------------------------------------------------

        consulta_ordens = MagicMock()

        consulta_ordens.filter.return_value \
            .order_by.return_value \
            .all.side_effect = [
                compras,
                vendas
            ]

        # ----------------------------------------------------
        # 2. Preservar os atributos originais do SQLAlchemy
        # ----------------------------------------------------

        ordem_simulada = SimpleNamespace(
            query=consulta_ordens,
            tipo=Ordem.tipo,
            status=Ordem.status,
            quantidade_restante_kg=Ordem.quantidade_restante_kg,
            preco_limite_kg=Ordem.preco_limite_kg,
            criado_em=Ordem.criado_em,
            id=Ordem.id
        )

        # ----------------------------------------------------
        # 3. Simular a consulta do volume negociado
        # ----------------------------------------------------

        consulta_execucoes = MagicMock()

        consulta_execucoes.scalar.return_value = Decimal("0")

        # ----------------------------------------------------
        # 4. Executar a rota com as dependências simuladas
        # ----------------------------------------------------

        with (
            patch.object(
                rotas_bolsa,
                "Ordem",
                ordem_simulada
            ),
            patch.object(
                db.session,
                "query",
                return_value=consulta_execucoes
            ),
            patch.object(
                rotas_bolsa,
                "render_template"
            ) as template_simulado,
            patch.object(
                rotas_bolsa,
                "flash"
            ) as aviso_simulado
        ):

            rotas_bolsa.painel.__wrapped__()

            template_simulado.assert_called_once()

            argumentos, contexto = (
                template_simulado.call_args
            )

            assert argumentos[0] == "bolsa.html"

            return contexto, aviso_simulado.called


# ============================================================
# 4. TESTE 1 - MERCADO CONSISTENTE
# ============================================================

print("\nTESTE 1 - Mercado consistente")

contexto, aviso = testar_painel(
    [compra],
    [venda]
)

assert contexto["erro_indicadores"] is False
assert contexto["melhor_compra"] == Decimal("26.00")
assert contexto["melhor_venda"] == Decimal("25.50")

assert contexto["ordens_compra"] == [compra]
assert contexto["ordens_venda"] == [venda]

assert contexto["indicadores_mercado"][
    "demanda_total_kg"
] == Decimal("30.000")

assert contexto["indicadores_negociacao"][
    "volume_potencial_kg"
] == Decimal("20.000")

assert aviso is False

print("OK - Mercado disponível")
print("OK - Indicadores consistentes")
print("OK - Livro de ordens preservado")


# ============================================================
# 5. TESTE 2 - CONFLITO DE IDENTIDADE
# ============================================================

print("\nTESTE 2 - Conflito de identidade")

venda_conflitante = SimpleNamespace(
    **vars(venda)
)

venda_conflitante.id = compra.id

contexto, aviso = testar_painel(
    [compra],
    [venda_conflitante]
)

assert contexto["erro_indicadores"] is True
assert contexto["indicadores_mercado"] is None
assert contexto["indicadores_negociacao"] is None
assert contexto["melhor_compra"] is None
assert contexto["melhor_venda"] is None
assert aviso is True

print("OK - Conflito identificado")
print("OK - Indicadores indisponíveis")
print("OK - Aviso de inconsistência acionado")


# ============================================================
# 6. TESTE 3 - ORDEM INVÁLIDA
# ============================================================

print("\nTESTE 3 - Ordem inválida")

compra_invalida = SimpleNamespace(
    **vars(compra)
)

compra_invalida.preco_limite_kg = Decimal("-10.00")

contexto, aviso = testar_painel(
    [compra_invalida],
    [venda]
)

assert contexto["erro_indicadores"] is True
assert contexto["indicadores_mercado"] is None
assert contexto["indicadores_negociacao"] is None
assert aviso is True

print("OK - Ordem inválida identificada")
print("OK - Indicadores protegidos")


# ============================================================
# 7. TESTE 4 - ORDENS DUPLICADAS
# ============================================================

print("\nTESTE 4 - Ordens duplicadas")

contexto, aviso = testar_painel(
    [compra, compra],
    [venda]
)

assert contexto["erro_indicadores"] is True
assert contexto["indicadores_mercado"] is None
assert contexto["indicadores_negociacao"] is None
assert aviso is True

print("OK - Duplicidade identificada")
print("OK - Indicadores protegidos")


# ============================================================
# 8. TESTE 5 - MERCADO VAZIO
# ============================================================

print("\nTESTE 5 - Mercado vazio")

contexto, aviso = testar_painel(
    [],
    []
)

assert contexto["erro_indicadores"] is False

assert contexto["melhor_compra"] is None
assert contexto["melhor_venda"] is None

assert contexto["indicadores_mercado"][
    "demanda_total_kg"
] == Decimal("0")

assert contexto["indicadores_mercado"][
    "oferta_total_kg"
] == Decimal("0")

assert contexto["indicadores_negociacao"][
    "volume_potencial_kg"
] == Decimal("0")

assert aviso is False

print("OK - Mercado vazio reconhecido")
print("OK - Nenhum alerta indevido")


# ============================================================
# 9. RESULTADO FINAL
# ============================================================

print("\n" + "=" * 60)
print("RESULTADO FINAL - INTEGRIDADE DO PAINEL")
print("=" * 60)

print("Todos os 5 testes foram aprovados!")
print("Controle de integridade validado!")
print("Indicadores protegidos!")
print("Consultas de ordens e execuções simuladas!")
print("Nenhuma negociação executada!")

print("=" * 60)


# ============================================================
# FIM DOS TESTES
# ORIGINTECH AMAZÔNIA
# ============================================================
