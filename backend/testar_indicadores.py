# ============================================================
# ORIGINTECH AMAZÔNIA
# Testes dos indicadores da Bolsa do Cacau
# ============================================================

from pathlib import Path
from decimal import Decimal
from datetime import datetime
from types import SimpleNamespace
from dotenv import load_dotenv


# ============================================================
# 1. CONFIGURAR O AMBIENTE
# ============================================================

load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app.bolsa.indicadores import (
    calcular_indicadores_mercado,
    calcular_indicadores_negociacao
)


# ============================================================
# 2. CRIAR ORDENS FICTÍCIAS
# ============================================================

compra = SimpleNamespace(
    id=4,
    usuario_id=5,
    tipo="compra",
    status="aberta",
    quantidade_restante_kg=Decimal("30.000"),
    preco_limite_kg=Decimal("26.00"),
    criado_em=datetime(2026, 12, 29, 10, 0)
)

venda = SimpleNamespace(
    id=3,
    usuario_id=2,
    tipo="venda",
    status="aberta",
    quantidade_restante_kg=Decimal("20.000"),
    preco_limite_kg=Decimal("25.50"),
    criado_em=datetime(2026, 12, 29, 9, 0)
)

ordens_compra = [compra]
ordens_venda = [venda]


# ============================================================
# 3. TESTAR INDICADORES DE MERCADO
# ============================================================

print("\n" + "=" * 60)
print("TESTE 1 - INDICADORES DE MERCADO")
print("=" * 60)

mercado = calcular_indicadores_mercado(
    ordens_compra,
    ordens_venda
)

for indicador, valor in mercado.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 3.1 Validar os resultados esperados
# ------------------------------------------------------------

assert mercado["total_ordens_compra"] == 1
assert mercado["total_ordens_venda"] == 1

assert mercado["demanda_total_kg"] == Decimal("30")
assert mercado["oferta_total_kg"] == Decimal("20")

assert mercado["melhor_preco_compra"] == Decimal("26.00")
assert mercado["melhor_preco_venda"] == Decimal("25.50")

assert mercado["spread"] == Decimal("-0.50")

print("\n✅ Teste 1 aprovado!")
# ============================================================
# 4. TESTAR INDICADORES DE NEGOCIAÇÃO POTENCIAL
# ============================================================

print("\n" + "=" * 60)
print("TESTE 2 - INDICADORES DE NEGOCIAÇÃO")
print("=" * 60)

negociacao = calcular_indicadores_negociacao(
    ordens_compra,
    ordens_venda
)

# ------------------------------------------------------------
# 4.1 Exibir os resultados
# ------------------------------------------------------------

for indicador, valor in negociacao.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 4.2 Validar os indicadores calculados
# ------------------------------------------------------------

assert negociacao["total_cruzamentos"] == 1

assert negociacao["volume_potencial_kg"] == Decimal("20")

assert negociacao["valor_potencial"] == Decimal("510.00")

assert negociacao["preco_medio_potencial"] == Decimal("25.50")


# ------------------------------------------------------------
# 4.3 Validar a combinação encontrada
# ------------------------------------------------------------

assert len(negociacao["combinacoes"]) == 1

combinacao = negociacao["combinacoes"][0]

assert combinacao["compra_id"] == 4
assert combinacao["venda_id"] == 3

assert combinacao["quantidade_kg"] == Decimal("20")

assert combinacao["preco_execucao_kg"] == Decimal("25.50")


# ------------------------------------------------------------
# 4.4 Garantir que as quantidades originais foram preservadas
# ------------------------------------------------------------

assert compra.quantidade_restante_kg == Decimal("30")
assert venda.quantidade_restante_kg == Decimal("20")

assert compra.status == "aberta"
assert venda.status == "aberta"

print("\n✅ Teste 2 aprovado!")
print("✅ Quantidades originais preservadas!")
print("✅ Status das ordens preservados!")
# ============================================================
# 5. TESTAR MERCADO SEM ORDENS
# ============================================================

print("\n" + "=" * 60)
print("TESTE 3 - MERCADO SEM ORDENS")
print("=" * 60)


# ------------------------------------------------------------
# 5.1 Calcular indicadores com listas vazias
# ------------------------------------------------------------

mercado_vazio = calcular_indicadores_mercado([], [])

negociacao_vazia = calcular_indicadores_negociacao([], [])


# ------------------------------------------------------------
# 5.2 Exibir os indicadores de mercado
# ------------------------------------------------------------

print("\nINDICADORES DE MERCADO")

for indicador, valor in mercado_vazio.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 5.3 Exibir os indicadores de negociação
# ------------------------------------------------------------

print("\nINDICADORES DE NEGOCIAÇÃO")

for indicador, valor in negociacao_vazia.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 5.4 Validar os indicadores de mercado
# ------------------------------------------------------------

assert mercado_vazio["total_ordens_compra"] == 0
assert mercado_vazio["total_ordens_venda"] == 0

assert mercado_vazio["demanda_total_kg"] == Decimal("0")
assert mercado_vazio["oferta_total_kg"] == Decimal("0")

assert mercado_vazio["melhor_preco_compra"] is None
assert mercado_vazio["melhor_preco_venda"] is None

assert mercado_vazio["spread"] is None


# ------------------------------------------------------------
# 5.5 Validar os indicadores de negociação
# ------------------------------------------------------------

assert negociacao_vazia["total_cruzamentos"] == 0

assert negociacao_vazia["volume_potencial_kg"] == Decimal("0")

assert negociacao_vazia["valor_potencial"] == Decimal("0")

assert negociacao_vazia["preco_medio_potencial"] is None

assert negociacao_vazia["combinacoes"] == []

print("\n✅ Teste 3 aprovado!")
print("✅ Mercado vazio tratado corretamente!")
# ============================================================
# 6. TESTAR MERCADO SOMENTE COM COMPRADORES
# ============================================================

print("\n" + "=" * 60)
print("TESTE 4 - MERCADO SOMENTE COM COMPRADORES")
print("=" * 60)


# ------------------------------------------------------------
# 6.1 Calcular os indicadores sem ordens de venda
# ------------------------------------------------------------

mercado_so_compras = calcular_indicadores_mercado(
    ordens_compra,
    []
)

negociacao_so_compras = calcular_indicadores_negociacao(
    ordens_compra,
    []
)


# ------------------------------------------------------------
# 6.2 Exibir os indicadores de mercado
# ------------------------------------------------------------

print("\nINDICADORES DE MERCADO")

for indicador, valor in mercado_so_compras.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 6.3 Exibir os indicadores de negociação
# ------------------------------------------------------------

print("\nINDICADORES DE NEGOCIAÇÃO")

for indicador, valor in negociacao_so_compras.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 6.4 Validar os indicadores de mercado
# ------------------------------------------------------------

assert mercado_so_compras["total_ordens_compra"] == 1
assert mercado_so_compras["total_ordens_venda"] == 0

assert mercado_so_compras["demanda_total_kg"] == Decimal("30")
assert mercado_so_compras["oferta_total_kg"] == Decimal("0")

assert mercado_so_compras["melhor_preco_compra"] == Decimal("26.00")
assert mercado_so_compras["melhor_preco_venda"] is None

assert mercado_so_compras["spread"] is None


# ------------------------------------------------------------
# 6.5 Validar os indicadores de negociação
# ------------------------------------------------------------

assert negociacao_so_compras["total_cruzamentos"] == 0

assert negociacao_so_compras["volume_potencial_kg"] == Decimal("0")

assert negociacao_so_compras["valor_potencial"] == Decimal("0")

assert negociacao_so_compras["preco_medio_potencial"] is None

assert negociacao_so_compras["combinacoes"] == []


# ------------------------------------------------------------
# 6.6 Garantir a preservação da ordem original
# ------------------------------------------------------------

assert compra.quantidade_restante_kg == Decimal("30")
assert compra.status == "aberta"

print("\n✅ Teste 4 aprovado!")
print("✅ Mercado somente com compradores tratado corretamente!")
print("✅ Ordem original preservada!")
# ============================================================
# 7. TESTAR MERCADO SOMENTE COM VENDEDORES
# ============================================================

print("\n" + "=" * 60)
print("TESTE 5 - MERCADO SOMENTE COM VENDEDORES")
print("=" * 60)


# ------------------------------------------------------------
# 7.1 Calcular os indicadores sem ordens de compra
# ------------------------------------------------------------

mercado_so_vendas = calcular_indicadores_mercado(
    [],
    ordens_venda
)

negociacao_so_vendas = calcular_indicadores_negociacao(
    [],
    ordens_venda
)


# ------------------------------------------------------------
# 7.2 Exibir os indicadores de mercado
# ------------------------------------------------------------

print("\nINDICADORES DE MERCADO")

for indicador, valor in mercado_so_vendas.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 7.3 Exibir os indicadores de negociação
# ------------------------------------------------------------

print("\nINDICADORES DE NEGOCIAÇÃO")

for indicador, valor in negociacao_so_vendas.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 7.4 Validar os indicadores de mercado
# ------------------------------------------------------------

assert mercado_so_vendas["total_ordens_compra"] == 0
assert mercado_so_vendas["total_ordens_venda"] == 1

assert mercado_so_vendas["demanda_total_kg"] == Decimal("0")
assert mercado_so_vendas["oferta_total_kg"] == Decimal("20")

assert mercado_so_vendas["melhor_preco_compra"] is None
assert mercado_so_vendas["melhor_preco_venda"] == Decimal("25.50")

assert mercado_so_vendas["spread"] is None


# ------------------------------------------------------------
# 7.5 Validar os indicadores de negociação
# ------------------------------------------------------------

assert negociacao_so_vendas["total_cruzamentos"] == 0

assert negociacao_so_vendas["volume_potencial_kg"] == Decimal("0")

assert negociacao_so_vendas["valor_potencial"] == Decimal("0")

assert negociacao_so_vendas["preco_medio_potencial"] is None

assert negociacao_so_vendas["combinacoes"] == []


# ------------------------------------------------------------
# 7.6 Garantir a preservação da ordem original
# ------------------------------------------------------------

assert venda.quantidade_restante_kg == Decimal("20")
assert venda.status == "aberta"

print("\n✅ Teste 5 aprovado!")
print("✅ Mercado somente com vendedores tratado corretamente!")
print("✅ Ordem original preservada!")
# ============================================================
# 8. TESTAR ORDENS COM PREÇOS INCOMPATÍVEIS
# ============================================================

print("\n" + "=" * 60)
print("TESTE 6 - ORDENS COM PREÇOS INCOMPATÍVEIS")
print("=" * 60)


# ------------------------------------------------------------
# 8.1 Criar uma ordem de compra incompatível
# ------------------------------------------------------------

compra_incompativel = SimpleNamespace(
    id=10,
    usuario_id=5,
    tipo="compra",
    status="aberta",
    quantidade_restante_kg=Decimal("30.000"),
    preco_limite_kg=Decimal("24.00"),
    criado_em=datetime(2026, 12, 29, 10, 0)
)


# ------------------------------------------------------------
# 8.2 Calcular os indicadores
# ------------------------------------------------------------

mercado_incompativel = calcular_indicadores_mercado(
    [compra_incompativel],
    ordens_venda
)

negociacao_incompativel = calcular_indicadores_negociacao(
    [compra_incompativel],
    ordens_venda
)


# ------------------------------------------------------------
# 8.3 Exibir os indicadores de mercado
# ------------------------------------------------------------

print("\nINDICADORES DE MERCADO")

for indicador, valor in mercado_incompativel.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 8.4 Exibir os indicadores de negociação
# ------------------------------------------------------------

print("\nINDICADORES DE NEGOCIAÇÃO")

for indicador, valor in negociacao_incompativel.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 8.5 Validar os indicadores de mercado
# ------------------------------------------------------------

assert mercado_incompativel["total_ordens_compra"] == 1
assert mercado_incompativel["total_ordens_venda"] == 1

assert mercado_incompativel["demanda_total_kg"] == Decimal("30")
assert mercado_incompativel["oferta_total_kg"] == Decimal("20")

assert mercado_incompativel["melhor_preco_compra"] == Decimal("24.00")
assert mercado_incompativel["melhor_preco_venda"] == Decimal("25.50")

assert mercado_incompativel["spread"] == Decimal("1.50")


# ------------------------------------------------------------
# 8.6 Validar a ausência de cruzamentos
# ------------------------------------------------------------

assert negociacao_incompativel["total_cruzamentos"] == 0

assert negociacao_incompativel["volume_potencial_kg"] == Decimal("0")

assert negociacao_incompativel["valor_potencial"] == Decimal("0")

assert negociacao_incompativel["preco_medio_potencial"] is None

assert negociacao_incompativel["combinacoes"] == []


# ------------------------------------------------------------
# 8.7 Garantir a preservação das ordens originais
# ------------------------------------------------------------

assert compra_incompativel.quantidade_restante_kg == Decimal("30")
assert venda.quantidade_restante_kg == Decimal("20")

assert compra_incompativel.status == "aberta"
assert venda.status == "aberta"

assert compra_incompativel.preco_limite_kg == Decimal("24.00")
assert venda.preco_limite_kg == Decimal("25.50")

print("\n✅ Teste 6 aprovado!")
print("✅ Preços incompatíveis tratados corretamente!")
print("✅ Nenhum cruzamento indevido identificado!")
print("✅ Ordens originais preservadas!")
# ============================================================
# 9. TESTAR MÚLTIPLOS CRUZAMENTOS E PREÇO MÉDIO PONDERADO
# ============================================================

print("\n" + "=" * 60)
print("TESTE 7 - MÚLTIPLOS CRUZAMENTOS")
print("=" * 60)


# ------------------------------------------------------------
# 9.1 Criar ordens fictícias de compra
# ------------------------------------------------------------

compra_21 = SimpleNamespace(
    id=21,
    usuario_id=1,
    tipo="compra",
    status="aberta",
    quantidade_restante_kg=Decimal("100.000"),
    preco_limite_kg=Decimal("27.00"),
    criado_em=datetime(2026, 12, 29, 11, 0)
)

compra_22 = SimpleNamespace(
    id=22,
    usuario_id=2,
    tipo="compra",
    status="aberta",
    quantidade_restante_kg=Decimal("60.000"),
    preco_limite_kg=Decimal("26.00"),
    criado_em=datetime(2026, 12, 29, 9, 0)
)


# ------------------------------------------------------------
# 9.2 Criar ordens fictícias de venda
# ------------------------------------------------------------

venda_23 = SimpleNamespace(
    id=23,
    usuario_id=3,
    tipo="venda",
    status="aberta",
    quantidade_restante_kg=Decimal("50.000"),
    preco_limite_kg=Decimal("25.00"),
    criado_em=datetime(2026, 12, 29, 12, 0)
)

venda_24 = SimpleNamespace(
    id=24,
    usuario_id=4,
    tipo="venda",
    status="aberta",
    quantidade_restante_kg=Decimal("80.000"),
    preco_limite_kg=Decimal("25.50"),
    criado_em=datetime(2026, 12, 29, 8, 0)
)


# ------------------------------------------------------------
# 9.3 Organizar as ordens
# ------------------------------------------------------------

compras_multiplas = [compra_21, compra_22]
vendas_multiplas = [venda_23, venda_24]


# ------------------------------------------------------------
# 9.4 Calcular os indicadores
# ------------------------------------------------------------

mercado_multiplo = calcular_indicadores_mercado(
    compras_multiplas,
    vendas_multiplas
)

negociacao_multipla = calcular_indicadores_negociacao(
    compras_multiplas,
    vendas_multiplas
)


# ------------------------------------------------------------
# 9.5 Exibir os indicadores
# ------------------------------------------------------------

print("\nINDICADORES DE MERCADO")

for indicador, valor in mercado_multiplo.items():
    print(f"{indicador}: {valor}")

print("\nINDICADORES DE NEGOCIAÇÃO")

for indicador, valor in negociacao_multipla.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 9.6 Validar os indicadores de mercado
# ------------------------------------------------------------

assert mercado_multiplo["total_ordens_compra"] == 2
assert mercado_multiplo["total_ordens_venda"] == 2

assert mercado_multiplo["demanda_total_kg"] == Decimal("160")
assert mercado_multiplo["oferta_total_kg"] == Decimal("130")

assert mercado_multiplo["melhor_preco_compra"] == Decimal("27.00")
assert mercado_multiplo["melhor_preco_venda"] == Decimal("25.00")

assert mercado_multiplo["spread"] == Decimal("-2.00")


# ------------------------------------------------------------
# 9.7 Validar os indicadores de negociação
# ------------------------------------------------------------

assert negociacao_multipla["total_cruzamentos"] == 3

assert negociacao_multipla["volume_potencial_kg"] == Decimal("130")

assert negociacao_multipla["valor_potencial"] == Decimal("3390.00")

preco_medio_esperado = Decimal("3390") / Decimal("130")

assert (
    negociacao_multipla["preco_medio_potencial"]
    == preco_medio_esperado
)


# ------------------------------------------------------------
# 9.8 Validar as combinações encontradas
# ------------------------------------------------------------

combinacoes_esperadas = [
    {
        "compra_id": 21,
        "venda_id": 23,
        "quantidade_kg": Decimal("50"),
        "preco_execucao_kg": Decimal("27.00")
    },
    {
        "compra_id": 21,
        "venda_id": 24,
        "quantidade_kg": Decimal("50"),
        "preco_execucao_kg": Decimal("25.50")
    },
    {
        "compra_id": 22,
        "venda_id": 24,
        "quantidade_kg": Decimal("30"),
        "preco_execucao_kg": Decimal("25.50")
    }
]

assert (
    negociacao_multipla["combinacoes"]
    == combinacoes_esperadas
)


# ------------------------------------------------------------
# 9.9 Garantir a preservação das ordens originais
# ------------------------------------------------------------

assert compra_21.quantidade_restante_kg == Decimal("100")
assert compra_22.quantidade_restante_kg == Decimal("60")

assert venda_23.quantidade_restante_kg == Decimal("50")
assert venda_24.quantidade_restante_kg == Decimal("80")

for ordem in compras_multiplas + vendas_multiplas:
    assert ordem.status == "aberta"

print("\n✅ Teste 7 aprovado!")
print("✅ Múltiplos cruzamentos validados!")
print("✅ Valor potencial calculado corretamente!")
print("✅ Preço médio ponderado validado!")
print("✅ Ordens originais preservadas!")
# ============================================================
# 10. TESTAR ORDENS CANCELADAS, PARCIAIS E SEM SALDO
# ============================================================

print("\n" + "=" * 60)
print("TESTE 8 - FILTRAGEM DE ORDENS")
print("=" * 60)


# ------------------------------------------------------------
# 10.1 Criar ordens fictícias de compra
# ------------------------------------------------------------

compra_31 = SimpleNamespace(
    id=31,
    usuario_id=1,
    tipo="compra",
    status="parcial",
    quantidade_restante_kg=Decimal("40.000"),
    preco_limite_kg=Decimal("26.00"),
    criado_em=datetime(2026, 12, 29, 10, 0)
)

compra_32 = SimpleNamespace(
    id=32,
    usuario_id=2,
    tipo="compra",
    status="cancelada",
    quantidade_restante_kg=Decimal("100.000"),
    preco_limite_kg=Decimal("30.00"),
    criado_em=datetime(2026, 12, 29, 8, 0)
)

compra_33 = SimpleNamespace(
    id=33,
    usuario_id=3,
    tipo="compra",
    status="aberta",
    quantidade_restante_kg=Decimal("0.000"),
    preco_limite_kg=Decimal("29.00"),
    criado_em=datetime(2026, 12, 29, 9, 0)
)


# ------------------------------------------------------------
# 10.2 Criar ordens fictícias de venda
# ------------------------------------------------------------

venda_34 = SimpleNamespace(
    id=34,
    usuario_id=4,
    tipo="venda",
    status="parcial",
    quantidade_restante_kg=Decimal("25.000"),
    preco_limite_kg=Decimal("25.00"),
    criado_em=datetime(2026, 12, 29, 9, 0)
)

venda_35 = SimpleNamespace(
    id=35,
    usuario_id=5,
    tipo="venda",
    status="cancelada",
    quantidade_restante_kg=Decimal("200.000"),
    preco_limite_kg=Decimal("20.00"),
    criado_em=datetime(2026, 12, 29, 7, 0)
)

venda_36 = SimpleNamespace(
    id=36,
    usuario_id=6,
    tipo="venda",
    status="aberta",
    quantidade_restante_kg=Decimal("0.000"),
    preco_limite_kg=Decimal("21.00"),
    criado_em=datetime(2026, 12, 29, 8, 0)
)


# ------------------------------------------------------------
# 10.3 Organizar as ordens
# ------------------------------------------------------------

compras_filtragem = [
    compra_31,
    compra_32,
    compra_33
]

vendas_filtragem = [
    venda_34,
    venda_35,
    venda_36
]


# ------------------------------------------------------------
# 10.4 Registrar o estado original das ordens
# ------------------------------------------------------------

todas_ordens = compras_filtragem + vendas_filtragem

estado_original = [
    vars(ordem).copy()
    for ordem in todas_ordens
]


# ------------------------------------------------------------
# 10.5 Calcular os indicadores
# ------------------------------------------------------------

mercado_filtrado = calcular_indicadores_mercado(
    compras_filtragem,
    vendas_filtragem
)

negociacao_filtrada = calcular_indicadores_negociacao(
    compras_filtragem,
    vendas_filtragem
)


# ------------------------------------------------------------
# 10.6 Exibir os indicadores
# ------------------------------------------------------------

print("\nINDICADORES DE MERCADO")

for indicador, valor in mercado_filtrado.items():
    print(f"{indicador}: {valor}")

print("\nINDICADORES DE NEGOCIAÇÃO")

for indicador, valor in negociacao_filtrada.items():
    print(f"{indicador}: {valor}")


# ------------------------------------------------------------
# 10.7 Validar os indicadores de mercado
# ------------------------------------------------------------

assert mercado_filtrado["total_ordens_compra"] == 1
assert mercado_filtrado["total_ordens_venda"] == 1

assert mercado_filtrado["demanda_total_kg"] == Decimal("40")
assert mercado_filtrado["oferta_total_kg"] == Decimal("25")

assert mercado_filtrado["melhor_preco_compra"] == Decimal("26.00")
assert mercado_filtrado["melhor_preco_venda"] == Decimal("25.00")

assert mercado_filtrado["spread"] == Decimal("-1.00")


# ------------------------------------------------------------
# 10.8 Validar os indicadores de negociação
# ------------------------------------------------------------

assert negociacao_filtrada["total_cruzamentos"] == 1

assert negociacao_filtrada["volume_potencial_kg"] == Decimal("25")

assert negociacao_filtrada["valor_potencial"] == Decimal("625.00")

assert negociacao_filtrada["preco_medio_potencial"] == Decimal("25.00")


# ------------------------------------------------------------
# 10.9 Validar a combinação encontrada
# ------------------------------------------------------------

assert negociacao_filtrada["combinacoes"] == [
    {
        "compra_id": 31,
        "venda_id": 34,
        "quantidade_kg": Decimal("25"),
        "preco_execucao_kg": Decimal("25.00")
    }
]


# ------------------------------------------------------------
# 10.10 Garantir a preservação de todas as ordens
# ------------------------------------------------------------

estado_final = [
    vars(ordem).copy()
    for ordem in todas_ordens
]

assert estado_original == estado_final

print("\n✅ Teste 8 aprovado!")
print("✅ Ordens canceladas desconsideradas!")
print("✅ Ordens sem saldo desconsideradas!")
print("✅ Ordens parciais consideradas corretamente!")
print("✅ Todas as ordens originais preservadas!")

# ============================================================
# TESTE 9 - ORDENS DUPLICADAS
# ============================================================

print("\n" + "=" * 60)
print("TESTE 9 - ORDENS DUPLICADAS")
print("=" * 60)

# 9.1 Criar listas com ordens repetidas

compras_duplicadas = [
    compra,
    compra,
    compra
]

vendas_duplicadas = [
    venda,
    venda
]

# 9.2 Preservar o estado original

estado_compra = vars(compra).copy()
estado_venda = vars(venda).copy()

# 9.3 Calcular indicadores de mercado

mercado_duplicado = calcular_indicadores_mercado(
    compras_duplicadas,
    vendas_duplicadas
)

# 9.4 Calcular indicadores de negociação

negociacao_duplicada = calcular_indicadores_negociacao(
    compras_duplicadas,
    vendas_duplicadas
)

# 9.5 Exibir indicadores de mercado

print("\nINDICADORES DE MERCADO")

for chave, valor in mercado_duplicado.items():
    print(f"{chave}: {valor}")

# 9.6 Exibir indicadores de negociação

print("\nINDICADORES DE NEGOCIAÇÃO")

for chave, valor in negociacao_duplicada.items():
    print(f"{chave}: {valor}")

# 9.7 Validar os indicadores de mercado

assert mercado_duplicado["total_ordens_compra"] == 1
assert mercado_duplicado["total_ordens_venda"] == 1

assert mercado_duplicado["demanda_total_kg"] == Decimal("30")
assert mercado_duplicado["oferta_total_kg"] == Decimal("20")

assert mercado_duplicado["melhor_preco_compra"] == Decimal("26.00")
assert mercado_duplicado["melhor_preco_venda"] == Decimal("25.50")
assert mercado_duplicado["spread"] == Decimal("-0.50")

# 9.8 Validar os indicadores de negociação

assert negociacao_duplicada["total_cruzamentos"] == 1

assert negociacao_duplicada["volume_potencial_kg"] == Decimal("20")

assert negociacao_duplicada["valor_potencial"] == Decimal("510")

assert negociacao_duplicada["preco_medio_potencial"] == Decimal("25.50")

# 9.9 Comparar com o resultado sem duplicidades

assert mercado_duplicado == calcular_indicadores_mercado(
    [compra],
    [venda]
)

assert negociacao_duplicada == calcular_indicadores_negociacao(
    [compra],
    [venda]
)

# 9.10 Garantir a preservação das ordens originais

assert vars(compra) == estado_compra
assert vars(venda) == estado_venda

# 9.11 Confirmar aprovação

print("\n✅ Teste 9 aprovado!")
print("✅ Ordens duplicadas desconsideradas!")
print("✅ Indicadores de mercado preservados!")
print("✅ Volume potencial sem duplicidade!")
print("✅ Ordens originais preservadas!")

# ============================================================
# TESTE 10 - ORDENS DUPLICADAS CONFLITANTES
# ============================================================

print("\n" + "=" * 60)
print("TESTE 10 - ORDENS DUPLICADAS CONFLITANTES")
print("=" * 60)

# 10.1 Criar uma cópia idêntica da ordem original

compra_identica = SimpleNamespace(
    **vars(compra)
)

# 10.2 Validar objetos distintos com informações iguais

assert compra_identica is not compra

assert calcular_indicadores_mercado(
    [compra, compra_identica],
    [venda]
) == calcular_indicadores_mercado(
    [compra],
    [venda]
)

assert calcular_indicadores_negociacao(
    [compra, compra_identica],
    [venda]
) == calcular_indicadores_negociacao(
    [compra],
    [venda]
)

print("✅ Objetos distintos com dados iguais tratados corretamente!")

# 10.3 Criar uma ordem com o mesmo ID,
# mas com quantidade e preço diferentes

compra_conflitante = SimpleNamespace(
    **vars(compra)
)

compra_conflitante.quantidade_restante_kg = Decimal("100.000")
compra_conflitante.preco_limite_kg = Decimal("28.00")

# 10.4 Preparar os dados conflitantes

compras_conflitantes = [
    compra,
    compra_conflitante
]

# 10.5 Preservar o estado das ordens

ordens_teste = [
    compra,
    compra_identica,
    compra_conflitante,
    venda
]

estado_original = [
    vars(ordem).copy()
    for ordem in ordens_teste
]

# 10.6 Testar a proteção nos dois cálculos

for funcao in (
    calcular_indicadores_mercado,
    calcular_indicadores_negociacao
):

    try:

        funcao(
            compras_conflitantes,
            [venda]
        )

    except ValueError as erro:

        assert "Dados conflitantes" in str(erro)

        print(f"\nFunção: {funcao.__name__}")
        print(f"Conflito identificado: {erro}")
        print("✅ Cálculo interrompido corretamente!")

    else:

        raise AssertionError(
            f"A função {funcao.__name__} "
            "aceitou ordens conflitantes!"
        )

# 10.7 Garantir a preservação das ordens

assert [
    vars(ordem)
    for ordem in ordens_teste
] == estado_original

# 10.8 Confirmar aprovação

print("\n✅ Teste 10 aprovado!")
print("✅ Duplicatas idênticas tratadas corretamente!")
print("✅ Ordens conflitantes bloqueadas!")
print("✅ Ambos os cálculos protegidos!")
print("✅ Ordens originais preservadas!")

# ============================================================
# TESTE 11 - VALORES NUMÉRICOS INVÁLIDOS
# ============================================================

print("\n" + "=" * 60)
print("TESTE 11 - VALORES NUMÉRICOS INVÁLIDOS")
print("=" * 60)

# ------------------------------------------------------------
# 11.1 Definir os valores inválidos
# ------------------------------------------------------------

valores_invalidos = [
    Decimal("0"),
    Decimal("-10"),
    Decimal("NaN"),
    Decimal("Infinity"),
    Decimal("-Infinity"),
    "abc",
    None,
    "25.50"
]

campos_numericos = [
    "quantidade_restante_kg",
    "preco_limite_kg"
]

# ------------------------------------------------------------
# 11.2 Obter os indicadores de referência
# ------------------------------------------------------------

mercado_referencia = calcular_indicadores_mercado(
    [compra],
    [venda]
)

negociacao_referencia = calcular_indicadores_negociacao(
    [compra],
    [venda]
)

# ------------------------------------------------------------
# 11.3 Criar listas para as ordens inválidas
# ------------------------------------------------------------

compras_invalidas = []
vendas_invalidas = []

proximo_id = 100

# ------------------------------------------------------------
# 11.4 Criar ordens com valores inválidos
# ------------------------------------------------------------

for ordem_original in (compra, venda):

    for campo in campos_numericos:

        for valor in valores_invalidos:

            # Criar uma cópia independente
            ordem_invalida = SimpleNamespace(
                **vars(ordem_original)
            )

            # Atribuir um ID exclusivo
            ordem_invalida.id = proximo_id

            proximo_id += 1

            # Inserir o valor inválido no campo testado
            setattr(
                ordem_invalida,
                campo,
                valor
            )

            # Separar compras e vendas
            if ordem_invalida.tipo == "compra":
                compras_invalidas.append(ordem_invalida)
            else:
                vendas_invalidas.append(ordem_invalida)

            print(
                f"Ordem #{ordem_invalida.id} | "
                f"{ordem_invalida.tipo} | "
                f"{campo}: {valor}"
            )

# ------------------------------------------------------------
# 11.5 Confirmar a quantidade de ordens inválidas
# ------------------------------------------------------------

assert len(compras_invalidas) == 16
assert len(vendas_invalidas) == 16

# ------------------------------------------------------------
# 11.6 Misturar ordens válidas e inválidas
# ------------------------------------------------------------

compras_teste = [compra] + compras_invalidas

vendas_teste = [venda] + vendas_invalidas

# ------------------------------------------------------------
# 11.7 Preservar o estado original das ordens
# ------------------------------------------------------------

todas_ordens_teste = compras_teste + vendas_teste

estado_original = [
    repr(vars(ordem))
    for ordem in todas_ordens_teste
]

# ------------------------------------------------------------
# 11.8 Calcular os indicadores
# ------------------------------------------------------------

mercado_validado = calcular_indicadores_mercado(
    compras_teste,
    vendas_teste
)

negociacao_validada = calcular_indicadores_negociacao(
    compras_teste,
    vendas_teste
)

# ------------------------------------------------------------
# 11.9 Exibir os resultados
# ------------------------------------------------------------

print("\nINDICADORES DE MERCADO")

for chave, valor in mercado_validado.items():
    print(f"{chave}: {valor}")

print("\nINDICADORES DE NEGOCIAÇÃO")

for chave, valor in negociacao_validada.items():
    print(f"{chave}: {valor}")

# ------------------------------------------------------------
# 11.10 Garantir que os indicadores não foram afetados
# ------------------------------------------------------------

assert mercado_validado == mercado_referencia

assert negociacao_validada == negociacao_referencia

# ------------------------------------------------------------
# 11.11 Testar um mercado somente com ordens inválidas
# ------------------------------------------------------------

assert calcular_indicadores_mercado(
    compras_invalidas,
    vendas_invalidas
) == calcular_indicadores_mercado([], [])

assert calcular_indicadores_negociacao(
    compras_invalidas,
    vendas_invalidas
) == calcular_indicadores_negociacao([], [])

# ------------------------------------------------------------
# 11.12 Garantir a preservação das ordens
# ------------------------------------------------------------

assert [
    repr(vars(ordem))
    for ordem in todas_ordens_teste
] == estado_original

# ------------------------------------------------------------
# 11.13 Confirmar aprovação
# ------------------------------------------------------------

print("\n✅ Teste 11 aprovado!")
print("✅ 32 ordens inválidas desconsideradas!")
print("✅ Indicadores de mercado preservados!")
print("✅ Indicadores de negociação preservados!")
print("✅ Mercado somente com ordens inválidas tratado!")
print("✅ Ordens originais preservadas!")

# ============================================================
# TESTE 12 - CONFLITO DE IDENTIDADE ENTRE COMPRAS E VENDAS
# ============================================================

print("\n" + "=" * 60)
print("TESTE 12 - CONFLITO DE IDENTIDADE")
print("=" * 60)

# ------------------------------------------------------------
# 12.1 Criar uma venda com o mesmo ID da compra
# ------------------------------------------------------------

venda_conflitante = SimpleNamespace(
    **vars(venda)
)

venda_conflitante.id = compra.id

# ------------------------------------------------------------
# 12.2 Criar uma venda inválida com o mesmo ID
# ------------------------------------------------------------

venda_invalida_conflitante = SimpleNamespace(
    **vars(venda_conflitante)
)

venda_invalida_conflitante.preco_limite_kg = Decimal("NaN")

# ------------------------------------------------------------
# 12.3 Definir os cenários de conflito
# ------------------------------------------------------------

cenarios_conflito = [
    (
        "Compra e venda com o mesmo ID",
        venda_conflitante
    ),
    (
        "Compra válida e venda inválida com o mesmo ID",
        venda_invalida_conflitante
    )
]

# ------------------------------------------------------------
# 12.4 Preservar o estado original das ordens
# ------------------------------------------------------------

ordens_teste = [
    compra,
    venda,
    venda_conflitante,
    venda_invalida_conflitante
]

estado_original = [
    repr(vars(ordem))
    for ordem in ordens_teste
]

# ------------------------------------------------------------
# 12.5 Testar os dois cálculos em cada cenário
# ------------------------------------------------------------

for descricao, ordem_conflitante in cenarios_conflito:

    print(f"\nCenário: {descricao}")

    for funcao in (
        calcular_indicadores_mercado,
        calcular_indicadores_negociacao
    ):

        try:

            funcao(
                [compra],
                [ordem_conflitante]
            )

        except ValueError as erro:

            assert "Conflito de identidade" in str(erro)

            assert f"[{compra.id}]" in str(erro)

            print(f"Função: {funcao.__name__}")
            print(f"Conflito identificado: {erro}")
            print("✅ Cálculo interrompido corretamente!")

        else:

            raise AssertionError(
                f"A função {funcao.__name__} "
                "aceitou um conflito de identidade!"
            )

# ------------------------------------------------------------
# 12.6 Garantir a preservação das ordens originais
# ------------------------------------------------------------

assert [
    repr(vars(ordem))
    for ordem in ordens_teste
] == estado_original

# ------------------------------------------------------------
# 12.7 Confirmar aprovação
# ------------------------------------------------------------

print("\n✅ Teste 12 aprovado!")
print("✅ Conflitos entre compras e vendas identificados!")
print("✅ Conflitos envolvendo valores inválidos identificados!")
print("✅ Ambos os cálculos protegidos!")
print("✅ Ordens originais preservadas!")

# ============================================================
# TESTE 13 - CONFLITOS INTERNOS ANTES DA FILTRAGEM
# ============================================================

print("\n" + "=" * 60)
print("TESTE 13 - CONFLITOS INTERNOS")
print("=" * 60)

# ------------------------------------------------------------
# 13.1 Definir os cenários de conflito
# ------------------------------------------------------------

cenarios_internos = [
    (
        "Preço NaN",
        "preco_limite_kg",
        Decimal("NaN")
    ),
    (
        "Quantidade zero",
        "quantidade_restante_kg",
        Decimal("0")
    ),
    (
        "Status cancelado",
        "status",
        "cancelada"
    ),
    (
        "Preço em formato inválido",
        "preco_limite_kg",
        "abc"
    ),
    (
        "Lote diferente",
        "lote_id",
        999
    )
]

# ------------------------------------------------------------
# 13.2 Testar conflitos nos dois lados do livro
# ------------------------------------------------------------

for ordem_original in (compra, venda):

    for descricao, campo, valor in cenarios_internos:

        # Criar uma cópia sem modificar a ordem original

        ordem_conflitante = SimpleNamespace(
            **vars(ordem_original)
        )

        setattr(
            ordem_conflitante,
            campo,
            valor
        )

        print(
            f"\nCenário: {ordem_original.tipo} "
            f"#{ordem_original.id} - {descricao}"
        )

        # ----------------------------------------------------
        # 13.3 Montar as listas de teste
        # ----------------------------------------------------

        if ordem_original.tipo == "compra":

            compras_teste = [
                compra,
                ordem_conflitante
            ]

            vendas_teste = [venda]

        else:

            compras_teste = [compra]

            vendas_teste = [
                venda,
                ordem_conflitante
            ]

        # ----------------------------------------------------
        # 13.4 Preservar o estado das ordens
        # ----------------------------------------------------

        ordens_teste = compras_teste + vendas_teste

        estado_original = [
            repr(vars(ordem))
            for ordem in ordens_teste
        ]

        # ----------------------------------------------------
        # 13.5 Testar os dois cálculos
        # ----------------------------------------------------

        for funcao in (
            calcular_indicadores_mercado,
            calcular_indicadores_negociacao
        ):

            try:

                funcao(
                    compras_teste,
                    vendas_teste
                )

            except ValueError as erro:

                assert (
                    "Dados conflitantes" in str(erro)
                )

                assert (
                    f"#{ordem_original.id}" in str(erro)
                )

                print(f"Função: {funcao.__name__}")
                print(f"Conflito identificado: {erro}")
                print("✅ Conflito bloqueado corretamente!")

            else:

                raise AssertionError(
                    f"A função {funcao.__name__} "
                    "aceitou uma ordem conflitante!"
                )

            # Verificar se as ordens foram preservadas

            assert [
                repr(vars(ordem))
                for ordem in ordens_teste
            ] == estado_original

# ------------------------------------------------------------
# 13.6 Confirmar aprovação
# ------------------------------------------------------------

print("\n✅ Teste 13 aprovado!")
print("✅ Conflitos internos de compra bloqueados!")
print("✅ Conflitos internos de venda bloqueados!")
print("✅ Conflitos identificados antes da filtragem!")
print("✅ Divergências de lote identificadas!")
print("✅ Ordens originais preservadas!")

# ============================================================
# TESTE 14 - EQUIVALÊNCIA NUMÉRICA ENTRE ORDENS
# ============================================================

print("\n" + "=" * 60)
print("TESTE 14 - EQUIVALÊNCIA NUMÉRICA")
print("=" * 60)

# ------------------------------------------------------------
# 14.1 Criar cópias das ordens originais
# ------------------------------------------------------------

compra_equivalente = SimpleNamespace(
    **vars(compra)
)

venda_equivalente = SimpleNamespace(
    **vars(venda)
)

# ------------------------------------------------------------
# 14.2 Alterar somente a representação dos valores
# ------------------------------------------------------------

compra_equivalente.quantidade_restante_kg = Decimal("30.0")
compra_equivalente.preco_limite_kg = Decimal("26.0")

venda_equivalente.quantidade_restante_kg = Decimal("20.0")
venda_equivalente.preco_limite_kg = Decimal("25.500")

# ------------------------------------------------------------
# 14.3 Confirmar a equivalência numérica
# ------------------------------------------------------------

assert (
    compra.quantidade_restante_kg
    == compra_equivalente.quantidade_restante_kg
)

assert (
    compra.preco_limite_kg
    == compra_equivalente.preco_limite_kg
)

assert (
    venda.quantidade_restante_kg
    == venda_equivalente.quantidade_restante_kg
)

assert (
    venda.preco_limite_kg
    == venda_equivalente.preco_limite_kg
)

# ------------------------------------------------------------
# 14.4 Montar as listas com ordens equivalentes
# ------------------------------------------------------------

compras_equivalentes = [
    compra,
    compra_equivalente
]

vendas_equivalentes = [
    venda,
    venda_equivalente
]

# ------------------------------------------------------------
# 14.5 Preservar o estado original das ordens
# ------------------------------------------------------------

ordens_teste = (
    compras_equivalentes
    + vendas_equivalentes
)

estado_original = [
    repr(vars(ordem))
    for ordem in ordens_teste
]

# ------------------------------------------------------------
# 14.6 Validar os indicadores de mercado
# ------------------------------------------------------------

mercado_original = calcular_indicadores_mercado(
    [compra],
    [venda]
)

mercado_equivalente = calcular_indicadores_mercado(
    compras_equivalentes,
    vendas_equivalentes
)

assert mercado_original == mercado_equivalente

assert mercado_equivalente["total_ordens_compra"] == 1
assert mercado_equivalente["total_ordens_venda"] == 1

print("\nINDICADORES DE MERCADO")

for chave, valor in mercado_equivalente.items():
    print(f"{chave}: {valor}")

# ------------------------------------------------------------
# 14.7 Validar os indicadores de negociação
# ------------------------------------------------------------

negociacao_original = calcular_indicadores_negociacao(
    [compra],
    [venda]
)

negociacao_equivalente = calcular_indicadores_negociacao(
    compras_equivalentes,
    vendas_equivalentes
)

assert negociacao_original == negociacao_equivalente

assert (
    negociacao_equivalente["volume_potencial_kg"]
    == Decimal("20.000")
)

assert (
    negociacao_equivalente["valor_potencial"]
    == Decimal("510.00")
)

print("\nINDICADORES DE NEGOCIAÇÃO")

for chave, valor in negociacao_equivalente.items():
    print(f"{chave}: {valor}")

# ------------------------------------------------------------
# 14.8 Verificar a independência da ordem das listas
# ------------------------------------------------------------

for funcao in (
    calcular_indicadores_mercado,
    calcular_indicadores_negociacao
):

    assert funcao(
        compras_equivalentes,
        vendas_equivalentes
    ) == funcao(
        list(reversed(compras_equivalentes)),
        list(reversed(vendas_equivalentes))
    )

# ------------------------------------------------------------
# 14.9 Garantir a preservação das ordens
# ------------------------------------------------------------

assert [
    repr(vars(ordem))
    for ordem in ordens_teste
] == estado_original

# ------------------------------------------------------------
# 14.10 Confirmar aprovação
# ------------------------------------------------------------

print("\n✅ Teste 14 aprovado!")
print("✅ Valores numericamente equivalentes aceitos!")
print("✅ Nenhum conflito indevido identificado!")
print("✅ Nenhuma duplicidade nos indicadores!")
print("✅ Ordem das listas não altera os valores!")
print("✅ Ordens originais preservadas!")

# ============================================================
# 11. RESULTADO FINAL
# ============================================================

print("\n" + "=" * 60)
print("RESULTADO FINAL - INDICADORES DA BOLSA")
print("=" * 60)

print("✅ Todos os 14 testes foram aprovados!")
print("✅ Indicadores de mercado validados!")
print("✅ Indicadores de negociação potencial validados!")
print("✅ Preço médio ponderado validado!")
print("✅ Nenhuma negociação foi executada!")
print("✅ Testes realizados com dados fictícios!")

print("=" * 60)
