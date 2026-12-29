
# ============================================================
# ORIGINTECH AMAZÔNIA
# TESTE DO CRUZAMENTO SEM ALTERAR AS ORDENS ORIGINAIS
# ============================================================

from pathlib import Path
from decimal import Decimal
from datetime import datetime
from types import SimpleNamespace
from dotenv import load_dotenv

# Carregar configurações antes de importar app
load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app.bolsa.cruzamento import (
    simular_cruzamento,
    remover_ordens_duplicadas
)


# ============================================================
# AUXILIAR PARA VERIFICAR COMBINAÇÕES
# ============================================================

def combinacoes_sem_preco(combinacoes):
    """
    Retorna as combinações sem o campo de preço,
    preservando os testes anteriores de quantidade.
    """
    return [
        {
            "compra_id": item["compra_id"],
            "venda_id": item["venda_id"],
            "quantidade_kg": item["quantidade_kg"]
        }
        for item in combinacoes
    ]


# ============================================================
# 1. CRIAR ORDENS FICTÍCIAS
# ============================================================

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


# ============================================================
# 2. GUARDAR AS QUANTIDADES ORIGINAIS
# ============================================================

quantidades_compra_antes = {
    ordem.id: ordem.quantidade_restante_kg
    for ordem in compras
}

quantidades_venda_antes = {
    ordem.id: ordem.quantidade_restante_kg
    for ordem in vendas
}


# ============================================================
# 3. EXECUTAR A SIMULAÇÃO
# ============================================================

resultado = simular_cruzamento(compras, vendas)

print("\n=== ORIGINTECH AMAZÔNIA ===")
print("TESTE DE CRUZAMENTO SEGURO\n")

for combinacao in resultado["combinacoes"]:
    print(
        f"Compra #{combinacao['compra_id']} "
        f"x Venda #{combinacao['venda_id']}: "
        f"{combinacao['quantidade_kg']} kg"
    )


# ============================================================
# 4. VERIFICAR AS COMBINAÇÕES
# ============================================================

assert combinacoes_sem_preco(resultado["combinacoes"]) == [
    {
        "compra_id": 2,
        "venda_id": 5,
        "quantidade_kg": Decimal("50")
    },
    {
        "compra_id": 2,
        "venda_id": 6,
        "quantidade_kg": Decimal("50")
    },
    {
        "compra_id": 3,
        "venda_id": 6,
        "quantidade_kg": Decimal("30")
    }
]

assert resultado["volume_potencial_kg"] == Decimal("130")
assert resultado["saldos_compra"][3] == Decimal("30")

print("\n✅ Volume potencial de 130 kg confirmado!")


# ============================================================
# 5. VERIFICAR QUE AS ORDENS NÃO FORAM MODIFICADAS
# ============================================================

quantidades_compra_depois = {
    ordem.id: ordem.quantidade_restante_kg
    for ordem in compras
}

quantidades_venda_depois = {
    ordem.id: ordem.quantidade_restante_kg
    for ordem in vendas
}

assert quantidades_compra_antes == quantidades_compra_depois
assert quantidades_venda_antes == quantidades_venda_depois

print("✅ Ordens originais preservadas!")

print("\nNenhuma negociação foi executada.")
print("Nenhuma alteração foi gravada no PostgreSQL.")


# ============================================================
# 6. TESTAR REPETIÇÃO DA SIMULAÇÃO
# ============================================================

segundo_resultado = simular_cruzamento(compras, vendas)

assert (
    segundo_resultado["combinacoes"]
    == resultado["combinacoes"]
)

assert (
    segundo_resultado["volume_potencial_kg"]
    == resultado["volume_potencial_kg"]
)

assert (
    segundo_resultado["saldos_compra"]
    == resultado["saldos_compra"]
)

assert (
    segundo_resultado["saldos_venda"]
    == resultado["saldos_venda"]
)

assert all(
    ordem.quantidade_restante_kg
    == quantidades_compra_antes[ordem.id]
    for ordem in compras
)

assert all(
    ordem.quantidade_restante_kg
    == quantidades_venda_antes[ordem.id]
    for ordem in vendas
)

print("\n✅ Simulação repetida com o mesmo resultado!")
print("✅ Nenhum saldo original foi consumido!")


# ============================================================
# 7. TESTAR ORDEM DE VENDA CANCELADA
# ============================================================

compras_teste = [
    SimpleNamespace(**vars(ordem))
    for ordem in compras
]

vendas_teste = [
    SimpleNamespace(**vars(ordem))
    for ordem in vendas
]

# Cancelar somente a Venda #5 na cópia
for venda in vendas_teste:
    if venda.id == 5:
        venda.status = "cancelada"

resultado_cancelamento = simular_cruzamento(
    compras_teste,
    vendas_teste
)

assert combinacoes_sem_preco(
    resultado_cancelamento["combinacoes"]
) == [
    {
        "compra_id": 2,
        "venda_id": 6,
        "quantidade_kg": Decimal("80")
    }
]

assert (
    resultado_cancelamento["volume_potencial_kg"]
    == Decimal("80")
)

assert vendas[0].status == "aberta"

print("\n✅ Ordem cancelada ignorada corretamente!")
print("✅ Volume potencial: 80 kg")
print("✅ Ordens originais preservadas!")


# ============================================================
# 8. IMPEDIR NEGOCIAÇÃO COM O PRÓPRIO USUÁRIO
# ============================================================

compras_teste_usuario = [
    SimpleNamespace(**vars(ordem))
    for ordem in compras
]

vendas_teste_usuario = [
    SimpleNamespace(**vars(ordem))
    for ordem in vendas
]

# Venda #5 terá o mesmo usuário da Compra #2
vendas_teste_usuario[0].usuario_id = 1

resultado_usuario = simular_cruzamento(
    compras_teste_usuario,
    vendas_teste_usuario
)

assert not any(
    combinacao["compra_id"] == 2
    and combinacao["venda_id"] == 5
    for combinacao in resultado_usuario["combinacoes"]
)

assert combinacoes_sem_preco(
    resultado_usuario["combinacoes"]
) == [
    {
        "compra_id": 2,
        "venda_id": 6,
        "quantidade_kg": Decimal("80")
    },
    {
        "compra_id": 3,
        "venda_id": 5,
        "quantidade_kg": Decimal("50")
    }
]

assert resultado_usuario["volume_potencial_kg"] == Decimal("130")
assert vendas[0].usuario_id == 3

print("\n✅ Negociação com o próprio usuário bloqueada!")
print("✅ Outras combinações válidas preservadas!")
print("✅ Ordens originais não modificadas!")


# ============================================================
# 9. TESTAR ORDEM DE COMPRA SEM SALDO
# ============================================================

compras_sem_saldo = [
    SimpleNamespace(**vars(ordem))
    for ordem in compras
]

vendas_sem_saldo = [
    SimpleNamespace(**vars(ordem))
    for ordem in vendas
]

# Zerar somente a Compra #2 na cópia
for compra in compras_sem_saldo:
    if compra.id == 2:
        compra.quantidade_restante_kg = Decimal("0")

resultado_sem_saldo = simular_cruzamento(
    compras_sem_saldo,
    vendas_sem_saldo
)

assert combinacoes_sem_preco(
    resultado_sem_saldo["combinacoes"]
) == [
    {
        "compra_id": 3,
        "venda_id": 5,
        "quantidade_kg": Decimal("50")
    },
    {
        "compra_id": 3,
        "venda_id": 6,
        "quantidade_kg": Decimal("10")
    }
]

assert (
    resultado_sem_saldo["volume_potencial_kg"]
    == Decimal("60")
)

assert compras[0].quantidade_restante_kg == Decimal("100")

print("\n✅ Ordem sem saldo ignorada corretamente!")
print("✅ Volume potencial: 60 kg")
print("✅ Ordem original preservada!")


# ============================================================
# 10. TESTAR O PREÇO HIPOTÉTICO DO CRUZAMENTO
# ============================================================

precos_por_combinacao = {
    (item["compra_id"], item["venda_id"]):
        item["preco_execucao_kg"]
    for item in resultado["combinacoes"]
}

assert precos_por_combinacao[(2, 5)] == Decimal("27.00")
assert precos_por_combinacao[(2, 6)] == Decimal("25.50")
assert precos_por_combinacao[(3, 6)] == Decimal("25.50")

print("\n✅ Preços hipotéticos do cruzamento conferidos!")
print("✅ Nenhuma ordem foi modificada!")


# ============================================================
# 11. TESTAR PRIORIDADE COM ORDENS EMBARALHADAS
# ============================================================

compras_embaralhadas = list(reversed(compras))
vendas_embaralhadas = list(reversed(vendas))

resultado_embaralhado = simular_cruzamento(
    compras_embaralhadas,
    vendas_embaralhadas
)

assert (
    resultado_embaralhado["combinacoes"]
    == resultado["combinacoes"]
)

assert (
    resultado_embaralhado["volume_potencial_kg"]
    == resultado["volume_potencial_kg"]
)

assert [ordem.id for ordem in compras] == [2, 3]
assert [ordem.id for ordem in vendas] == [5, 6]

print("\n✅ Prioridade preservada com listas embaralhadas!")
print("✅ Quantidades e preços mantidos!")
print("✅ Ordens originais preservadas!")


# ============================================================
# 12. TESTAR ORDEM DUPLICADA NA ENTRADA
# ============================================================

compras_duplicadas = [
    compras[0],
    compras[0],
    compras[1]
]

resultado_duplicado = simular_cruzamento(
    compras_duplicadas,
    vendas
)

print("\n=== TESTE DE ORDEM DUPLICADA ===")

print(
    "Volume potencial calculado:",
    resultado_duplicado["volume_potencial_kg"],
    "kg"
)

print(
    "Combinações encontradas:",
    len(resultado_duplicado["combinacoes"])
)

assert (
    resultado_duplicado["combinacoes"]
    == resultado["combinacoes"]
)

assert resultado_duplicado["volume_potencial_kg"] == Decimal("130")

print("✅ Ordem duplicada idêntica ignorada corretamente!")
print("✅ Nenhum volume adicional foi criado!")


# ============================================================
# 13. DETECTAR ORDENS DUPLICADAS COM DADOS DIFERENTES
# ============================================================

# Criar duas versões fictícias com o mesmo ID
ordem_original = SimpleNamespace(
    id=2,
    tipo="compra",
    status="aberta",
    usuario_id=1,
    quantidade_restante_kg=Decimal("100"),
    preco_limite_kg=Decimal("27.00"),
    criado_em=datetime(2026, 10, 23, 11, 0)
)

ordem_conflitante = SimpleNamespace(
    id=2,
    tipo="compra",
    status="aberta",
    usuario_id=1,
    quantidade_restante_kg=Decimal("200"),
    preco_limite_kg=Decimal("28.00"),
    criado_em=datetime(2026, 10, 23, 11, 0)
)

print("\n=== TESTE DE DADOS CONFLITANTES ===")

try:
    remover_ordens_duplicadas(
        [ordem_original, ordem_conflitante]
    )

except ValueError as erro:
    assert "Dados conflitantes" in str(erro)

    print("✅ Conflito identificado corretamente!")
    print("✅ Simulação interrompida com segurança!")
    print("Mensagem:", erro)

else:
    raise AssertionError(
        "Falha: o simulador aceitou ordens conflitantes!"
    )



# ============================================================
# 14. TESTAR PREÇOS INCOMPATÍVEIS
# ============================================================

# Criar uma compra fictícia
compra_incompativel = SimpleNamespace(
    id=20,
    tipo="compra",
    status="aberta",
    usuario_id=1,
    quantidade_restante_kg=Decimal("100"),
    preco_limite_kg=Decimal("24.00"),
    criado_em=datetime(2026, 10, 23, 10, 0)
)

# Criar uma venda fictícia
venda_incompativel = SimpleNamespace(
    id=21,
    tipo="venda",
    status="aberta",
    usuario_id=2,
    quantidade_restante_kg=Decimal("100"),
    preco_limite_kg=Decimal("26.00"),
    criado_em=datetime(2026, 10, 23, 11, 0)
)

# Executar a simulação
resultado_incompativel = simular_cruzamento(
    [compra_incompativel],
    [venda_incompativel]
)

# Não deve haver nenhuma combinação
assert resultado_incompativel["combinacoes"] == []

# O volume potencial deve ser zero
assert resultado_incompativel["volume_potencial_kg"] == Decimal("0")

# As quantidades originais devem permanecer intactas
assert compra_incompativel.quantidade_restante_kg == Decimal("100")
assert venda_incompativel.quantidade_restante_kg == Decimal("100")

print("\n✅ Preços incompatíveis bloqueados corretamente!")
print("✅ Volume potencial: 0 kg")
print("✅ Ordens originais preservadas!")


# ============================================================
# 15. TESTAR NEGOCIAÇÕES PARCIAIS COM DOIS COMPRADORES
# ============================================================

# Comprador A solicita 60 kg
compra_a = SimpleNamespace(
    id=30,
    tipo="compra",
    status="aberta",
    usuario_id=10,
    quantidade_restante_kg=Decimal("60"),
    preco_limite_kg=Decimal("27.00"),
    criado_em=datetime(2026, 10, 23, 9, 0)
)

# Comprador B solicita 60 kg
compra_b = SimpleNamespace(
    id=31,
    tipo="compra",
    status="aberta",
    usuario_id=11,
    quantidade_restante_kg=Decimal("60"),
    preco_limite_kg=Decimal("26.00"),
    criado_em=datetime(2026, 10, 23, 10, 0)
)

# Produtor oferece 100 kg
venda_unica = SimpleNamespace(
    id=32,
    tipo="venda",
    status="aberta",
    usuario_id=12,
    quantidade_restante_kg=Decimal("100"),
    preco_limite_kg=Decimal("25.00"),
    criado_em=datetime(2026, 10, 23, 8, 0)
)

resultado_parcial = simular_cruzamento(
    [compra_b, compra_a],
    [venda_unica]
)

# Comprador A tem prioridade pelo maior preço
assert combinacoes_sem_preco(
    resultado_parcial["combinacoes"]
) == [
    {
        "compra_id": 30,
        "venda_id": 32,
        "quantidade_kg": Decimal("60")
    },
    {
        "compra_id": 31,
        "venda_id": 32,
        "quantidade_kg": Decimal("40")
    }
]

# A soma não pode ultrapassar os 100 kg disponíveis
assert resultado_parcial["volume_potencial_kg"] == Decimal("100")

# O segundo comprador ainda terá 20 kg não atendidos
assert resultado_parcial["saldos_compra"][31] == Decimal("20")

# A venda ficou sem saldo na simulação
assert resultado_parcial["saldos_venda"][32] == Decimal("0")

# Nenhum objeto original foi alterado
assert compra_a.quantidade_restante_kg == Decimal("60")
assert compra_b.quantidade_restante_kg == Decimal("60")
assert venda_unica.quantidade_restante_kg == Decimal("100")

print("\n✅ Negociações parciais calculadas corretamente!")
print("✅ Comprador A: 60 kg")
print("✅ Comprador B: 40 kg")
print("✅ Volume potencial total: 100 kg")
print("✅ Saldos originais preservados!")


# ============================================================
# 16. TESTAR PRIORIDADE POR HORÁRIO NO MESMO PREÇO
# ============================================================

# Comprador A: ordem mais antiga
compra_antiga = SimpleNamespace(
    id=40,
    tipo="compra",
    status="aberta",
    usuario_id=20,
    quantidade_restante_kg=Decimal("70"),
    preco_limite_kg=Decimal("27.00"),
    criado_em=datetime(2026, 10, 23, 8, 0)
)

# Comprador B: ordem mais recente
compra_recente = SimpleNamespace(
    id=41,
    tipo="compra",
    status="aberta",
    usuario_id=21,
    quantidade_restante_kg=Decimal("70"),
    preco_limite_kg=Decimal("27.00"),
    criado_em=datetime(2026, 10, 23, 10, 0)
)

# Venda com somente 100 kg disponíveis
venda_prioridade = SimpleNamespace(
    id=42,
    tipo="venda",
    status="aberta",
    usuario_id=22,
    quantidade_restante_kg=Decimal("100"),
    preco_limite_kg=Decimal("25.00"),
    criado_em=datetime(2026, 10, 23, 7, 0)
)

# Enviar propositalmente a ordem recente primeiro
resultado_horario = simular_cruzamento(
    [compra_recente, compra_antiga],
    [venda_prioridade]
)

# A ordem mais antiga deve ser atendida primeiro
assert combinacoes_sem_preco(
    resultado_horario["combinacoes"]
) == [
    {
        "compra_id": 40,
        "venda_id": 42,
        "quantidade_kg": Decimal("70")
    },
    {
        "compra_id": 41,
        "venda_id": 42,
        "quantidade_kg": Decimal("30")
    }
]

assert resultado_horario["volume_potencial_kg"] == Decimal("100")
assert resultado_horario["saldos_compra"][41] == Decimal("40")

# Garantir que os objetos originais não foram alterados
assert compra_antiga.quantidade_restante_kg == Decimal("70")
assert compra_recente.quantidade_restante_kg == Decimal("70")
assert venda_prioridade.quantidade_restante_kg == Decimal("100")

print("\n✅ Prioridade por horário respeitada!")
print("✅ Compra antiga atendida primeiro: 70 kg")
print("✅ Compra recente atendida depois: 30 kg")
print("✅ Volume potencial: 100 kg")
print("✅ Ordens originais preservadas!")


# ============================================================
# 17. TESTAR DESEMPATE PELO ID
# ============================================================

# As duas compras possuem o mesmo preço e horário
horario_igual = datetime(2026, 10, 23, 9, 0)

compra_id_menor = SimpleNamespace(
    id=50,
    tipo="compra",
    status="aberta",
    usuario_id=30,
    quantidade_restante_kg=Decimal("70"),
    preco_limite_kg=Decimal("27.00"),
    criado_em=horario_igual
)

compra_id_maior = SimpleNamespace(
    id=51,
    tipo="compra",
    status="aberta",
    usuario_id=31,
    quantidade_restante_kg=Decimal("70"),
    preco_limite_kg=Decimal("27.00"),
    criado_em=horario_igual
)

venda_desempate = SimpleNamespace(
    id=52,
    tipo="venda",
    status="aberta",
    usuario_id=32,
    quantidade_restante_kg=Decimal("100"),
    preco_limite_kg=Decimal("25.00"),
    criado_em=datetime(2026, 10, 23, 8, 0)
)

# Enviamos o maior ID primeiro, de propósito
resultado_desempate = simular_cruzamento(
    [compra_id_maior, compra_id_menor],
    [venda_desempate]
)

assert combinacoes_sem_preco(
    resultado_desempate["combinacoes"]
) == [
    {
        "compra_id": 50,
        "venda_id": 52,
        "quantidade_kg": Decimal("70")
    },
    {
        "compra_id": 51,
        "venda_id": 52,
        "quantidade_kg": Decimal("30")
    }
]

assert resultado_desempate["volume_potencial_kg"] == Decimal("100")
assert resultado_desempate["saldos_compra"][51] == Decimal("40")

assert compra_id_menor.quantidade_restante_kg == Decimal("70")
assert compra_id_maior.quantidade_restante_kg == Decimal("70")
assert venda_desempate.quantidade_restante_kg == Decimal("100")

print("\n✅ Desempate pelo ID respeitado!")
print("✅ Compra #50 atendida primeiro: 70 kg")
print("✅ Compra #51 atendida depois: 30 kg")
print("✅ Volume potencial: 100 kg")
print("✅ Ordens originais preservadas!")


# ============================================================
# 18. TESTAR PRIORIDADE PELO MENOR PREÇO DE VENDA
# ============================================================

# Comprador solicita 80 kg
compra_teste_vendas = SimpleNamespace(
    id=60,
    tipo="compra",
    status="aberta",
    usuario_id=40,
    quantidade_restante_kg=Decimal("80"),
    preco_limite_kg=Decimal("27.00"),
    criado_em=datetime(2026, 10, 23, 12, 0)
)

# Produtor A: menor preço
venda_barata = SimpleNamespace(
    id=61,
    tipo="venda",
    status="aberta",
    usuario_id=41,
    quantidade_restante_kg=Decimal("50"),
    preco_limite_kg=Decimal("24.00"),
    criado_em=datetime(2026, 10, 23, 11, 0)
)

# Produtor B: preço intermediário
venda_intermediaria = SimpleNamespace(
    id=62,
    tipo="venda",
    status="aberta",
    usuario_id=42,
    quantidade_restante_kg=Decimal("50"),
    preco_limite_kg=Decimal("25.00"),
    criado_em=datetime(2026, 10, 23, 10, 0)
)

# Produtor C: maior preço
venda_cara = SimpleNamespace(
    id=63,
    tipo="venda",
    status="aberta",
    usuario_id=43,
    quantidade_restante_kg=Decimal("50"),
    preco_limite_kg=Decimal("26.00"),
    criado_em=datetime(2026, 10, 23, 8, 0)
)

# Enviar propositalmente a venda mais cara primeiro
resultado_prioridade_vendas = simular_cruzamento(
    [compra_teste_vendas],
    [
        venda_cara,
        venda_intermediaria,
        venda_barata
    ]
)

# Conferir a prioridade das vendas
assert combinacoes_sem_preco(
    resultado_prioridade_vendas["combinacoes"]
) == [
    {
        "compra_id": 60,
        "venda_id": 61,
        "quantidade_kg": Decimal("50")
    },
    {
        "compra_id": 60,
        "venda_id": 62,
        "quantidade_kg": Decimal("30")
    }
]

# Conferir o volume potencial
assert (
    resultado_prioridade_vendas["volume_potencial_kg"]
    == Decimal("80")
)

# Conferir os saldos simulados
assert resultado_prioridade_vendas["saldos_compra"][60] == Decimal("0")
assert resultado_prioridade_vendas["saldos_venda"][61] == Decimal("0")
assert resultado_prioridade_vendas["saldos_venda"][62] == Decimal("20")
assert resultado_prioridade_vendas["saldos_venda"][63] == Decimal("50")

# Garantir que as ordens originais permanecem intactas
assert compra_teste_vendas.quantidade_restante_kg == Decimal("80")
assert venda_barata.quantidade_restante_kg == Decimal("50")
assert venda_intermediaria.quantidade_restante_kg == Decimal("50")
assert venda_cara.quantidade_restante_kg == Decimal("50")

print("\n✅ Prioridade pelo menor preço de venda respeitada!")
print("✅ Venda #61 atendida primeiro: 50 kg")
print("✅ Venda #62 atendida depois: 30 kg")
print("✅ Venda #63 não utilizada")
print("✅ Volume potencial: 80 kg")
print("✅ Ordens originais preservadas!")


# ============================================================
# 19. TESTAR PRIORIDADE POR HORÁRIO ENTRE VENDEDORES
# ============================================================

# Comprador solicita 100 kg
compra_horario_vendas = SimpleNamespace(
    id=70,
    tipo="compra",
    status="aberta",
    usuario_id=50,
    quantidade_restante_kg=Decimal("100"),
    preco_limite_kg=Decimal("27.00"),
    criado_em=datetime(2026, 10, 23, 12, 0)
)

# Produtor A: venda mais antiga
venda_antiga = SimpleNamespace(
    id=71,
    tipo="venda",
    status="aberta",
    usuario_id=51,
    quantidade_restante_kg=Decimal("70"),
    preco_limite_kg=Decimal("25.00"),
    criado_em=datetime(2026, 10, 23, 8, 0)
)

# Produtor B: venda mais recente
venda_recente = SimpleNamespace(
    id=72,
    tipo="venda",
    status="aberta",
    usuario_id=52,
    quantidade_restante_kg=Decimal("70"),
    preco_limite_kg=Decimal("25.00"),
    criado_em=datetime(2026, 10, 23, 10, 0)
)

# Enviar a venda mais recente primeiro, de propósito
resultado_horario_vendas = simular_cruzamento(
    [compra_horario_vendas],
    [venda_recente, venda_antiga]
)

# Conferir as combinações esperadas
assert combinacoes_sem_preco(
    resultado_horario_vendas["combinacoes"]
) == [
    {
        "compra_id": 70,
        "venda_id": 71,
        "quantidade_kg": Decimal("70")
    },
    {
        "compra_id": 70,
        "venda_id": 72,
        "quantidade_kg": Decimal("30")
    }
]

# Conferir o volume potencial
assert (
    resultado_horario_vendas["volume_potencial_kg"]
    == Decimal("100")
)

# Conferir os saldos simulados
assert resultado_horario_vendas["saldos_compra"][70] == Decimal("0")
assert resultado_horario_vendas["saldos_venda"][71] == Decimal("0")
assert resultado_horario_vendas["saldos_venda"][72] == Decimal("40")

# Conferir os preços hipotéticos
assert all(
    item["preco_execucao_kg"] == Decimal("25.00")
    for item in resultado_horario_vendas["combinacoes"]
)

# Garantir que as ordens originais não mudaram
assert compra_horario_vendas.quantidade_restante_kg == Decimal("100")
assert venda_antiga.quantidade_restante_kg == Decimal("70")
assert venda_recente.quantidade_restante_kg == Decimal("70")

print("\n✅ Prioridade por horário entre vendedores respeitada!")
print("✅ Venda antiga atendida primeiro: 70 kg")
print("✅ Venda recente atendida depois: 30 kg")
print("✅ Volume potencial: 100 kg")
print("✅ Preços hipotéticos conferidos!")
print("✅ Ordens originais preservadas!")


# ============================================================
# 20. TESTAR DESEMPATE PELO ID ENTRE VENDEDORES
# ============================================================

# Mesmo horário para as duas vendas
horario_igual_vendas = datetime(2026, 10, 23, 9, 0)

# Comprador solicita 100 kg
compra_desempate_vendas = SimpleNamespace(
    id=80,
    tipo="compra",
    status="aberta",
    usuario_id=60,
    quantidade_restante_kg=Decimal("100"),
    preco_limite_kg=Decimal("27.00"),
    criado_em=datetime(2026, 10, 23, 12, 0)
)

# Venda com menor ID
venda_id_menor = SimpleNamespace(
    id=81,
    tipo="venda",
    status="aberta",
    usuario_id=61,
    quantidade_restante_kg=Decimal("70"),
    preco_limite_kg=Decimal("25.00"),
    criado_em=horario_igual_vendas
)

# Venda com maior ID
venda_id_maior = SimpleNamespace(
    id=82,
    tipo="venda",
    status="aberta",
    usuario_id=62,
    quantidade_restante_kg=Decimal("70"),
    preco_limite_kg=Decimal("25.00"),
    criado_em=horario_igual_vendas
)

# Enviar propositalmente o maior ID primeiro
resultado_desempate_vendas = simular_cruzamento(
    [compra_desempate_vendas],
    [venda_id_maior, venda_id_menor]
)

# Conferir a ordem das combinações
assert combinacoes_sem_preco(
    resultado_desempate_vendas["combinacoes"]
) == [
    {
        "compra_id": 80,
        "venda_id": 81,
        "quantidade_kg": Decimal("70")
    },
    {
        "compra_id": 80,
        "venda_id": 82,
        "quantidade_kg": Decimal("30")
    }
]

# Conferir o volume potencial
assert (
    resultado_desempate_vendas["volume_potencial_kg"]
    == Decimal("100")
)

# Conferir os saldos simulados
assert resultado_desempate_vendas["saldos_compra"][80] == Decimal("0")
assert resultado_desempate_vendas["saldos_venda"][81] == Decimal("0")
assert resultado_desempate_vendas["saldos_venda"][82] == Decimal("40")

# Conferir os preços hipotéticos
assert all(
    item["preco_execucao_kg"] == Decimal("25.00")
    for item in resultado_desempate_vendas["combinacoes"]
)

# Garantir que as ordens originais foram preservadas
assert compra_desempate_vendas.quantidade_restante_kg == Decimal("100")
assert venda_id_menor.quantidade_restante_kg == Decimal("70")
assert venda_id_maior.quantidade_restante_kg == Decimal("70")

print("\n✅ Desempate pelo ID entre vendedores respeitado!")
print("✅ Venda #81 atendida primeiro: 70 kg")
print("✅ Venda #82 atendida depois: 30 kg")
print("✅ Volume potencial: 100 kg")
print("✅ Preços hipotéticos conferidos!")
print("✅ Ordens originais preservadas!")

# ============================================================
# RESULTADO FINAL DOS TESTES
# ============================================================

print("\n" + "=" * 60)
print("RESULTADO FINAL - CRUZAMENTO SEGURO")
print("=" * 60)

print("✅ Todos os 20 testes foram aprovados!")
print("✅ Prioridades de compra e venda verificadas!")
print("✅ Formação de preços hipotéticos validada!")
print("✅ Ordens originais preservadas!")
print("✅ Nenhuma negociação foi executada!")
print("=" * 60)
