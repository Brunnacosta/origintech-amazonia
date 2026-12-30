# ============================================================
# ORIGINTECH AMAZÔNIA
# Módulo de Inteligência da Bolsa do Cacau
# ============================================================

from decimal import Decimal, InvalidOperation

from app.bolsa.cruzamento import (
    simular_cruzamento,
    remover_ordens_duplicadas
)

# ============================================================
# 0.0 VALIDAR CONFLITOS ANTES DA FILTRAGEM
# ============================================================

def validar_conflitos_antes_filtragem(ordens):
    """
    Identifica ordens com o mesmo ID e dados conflitantes.
    Não modifica as ordens originais.
    """

    ordens_por_id = {}

    for ordem in ordens:

        # Identificar os atributos relevantes

        dados = (
            ordem.tipo,
            ordem.status,
            ordem.usuario_id,
            ordem.criado_em,
            getattr(ordem, "lote_id", None),
            ordem.quantidade_restante_kg,
            ordem.preco_limite_kg
        )

        # Criar uma assinatura segura para comparação

        assinatura = tuple(
            (type(valor), valor)
            if isinstance(valor, Decimal) and valor.is_finite()
            else (type(valor), repr(valor))
            for valor in dados
        )

        # Verificar conflitos entre registros com o mesmo ID

        if ordem.id in ordens_por_id:

            if ordens_por_id[ordem.id] != assinatura:

                raise ValueError(
                    f"Dados conflitantes para a ordem #{ordem.id}."
                )

        else:

            ordens_por_id[ordem.id] = assinatura

# ============================================================
# 0. VALIDAR E PREPARAR ORDENS PARA OS INDICADORES
# ============================================================

def preparar_ordens_validas(ordens, tipo_esperado):
    """
    Seleciona ordens aptas para os cálculos dos indicadores.

    Regras:
    - Tipo de ordem correspondente ao esperado.
    - Status aberta ou parcial.
    - Quantidade e preço finitos e positivos.
    - Ausência de duplicidades entre as ordens válidas.

    Não modifica as ordens originais.
    """
        # Verificar conflitos antes de descartar ordens inválidas
    validar_conflitos_antes_filtragem(ordens)

    ordens_validas = []

    for ordem in ordens:

        # ----------------------------------------------------
        # 0.1 Validar o tipo da ordem
        # ----------------------------------------------------

        if ordem.tipo != tipo_esperado:
            continue

        # ----------------------------------------------------
        # 0.2 Validar o status
        # ----------------------------------------------------

        if ordem.status not in ("aberta", "parcial"):
            continue

        # ----------------------------------------------------
        # 0.3 Validar os dados numéricos
        # ----------------------------------------------------

        try:
            quantidade = Decimal(
                str(ordem.quantidade_restante_kg)
            )

            preco = Decimal(
                str(ordem.preco_limite_kg)
            )

        except (InvalidOperation, ValueError, TypeError):
            continue

        # ----------------------------------------------------
        # 0.4 Rejeitar NaN e Infinity
        # ----------------------------------------------------

        if not quantidade.is_finite():
            continue

        if not preco.is_finite():
            continue

        # ----------------------------------------------------
        # 0.5 Validar quantidade e preço positivos
        # ----------------------------------------------------

        if quantidade <= 0:
            continue

        if preco <= 0:
            continue

        # ----------------------------------------------------
        # 0.6 Preservar o contrato numérico do motor
        # ----------------------------------------------------

        if not isinstance(
            ordem.quantidade_restante_kg, Decimal
        ):
            continue

        if not isinstance(
            ordem.preco_limite_kg, Decimal
        ):
            continue

        # ----------------------------------------------------
        # 0.7 Adicionar a ordem válida
        # ----------------------------------------------------

        ordens_validas.append(ordem)

    # --------------------------------------------------------
    # 0.8 Remover duplicidades entre as ordens válidas
    # --------------------------------------------------------

    return remover_ordens_duplicadas(ordens_validas)


# ============================================================
# 0.9 VALIDAR IDENTIDADE ENTRE COMPRAS E VENDAS
# ============================================================

def validar_identidade_ordens(ordens_compra, ordens_venda):
    """
    Impede que um mesmo ID esteja presente nos dois lados
    do livro de ordens.

    Não modifica as ordens originais.
    """

    # Identificar os IDs das ordens de compra

    ids_compra = {
        ordem.id
        for ordem in ordens_compra
    }

    # Identificar os IDs das ordens de venda

    ids_venda = {
        ordem.id
        for ordem in ordens_venda
    }

    # Identificar IDs presentes nos dois conjuntos

    ids_conflitantes = ids_compra.intersection(
        ids_venda
    )

    # Interromper o cálculo caso exista conflito

    if ids_conflitantes:

        raise ValueError(
            "Conflito de identidade entre compras e vendas. "
            f"IDs conflitantes: {sorted(ids_conflitantes)}"
        )


# ============================================================
# 1. CALCULAR INDICADORES BÁSICOS DO MERCADO
# ============================================================

def calcular_indicadores_mercado(ordens_compra, ordens_venda):
    """
    Calcula os principais indicadores do livro de ordens.

    Esta função realiza apenas cálculos.
    Não executa negociações e não altera o banco de dados.
    """

    # --------------------------------------------------------
    # 1.0 Validar a identidade global das ordens
    # --------------------------------------------------------

    validar_identidade_ordens(
        ordens_compra,
        ordens_venda
    )

    # --------------------------------------------------------
    # 1.1 Selecionar e validar ordens de compra
    # --------------------------------------------------------

    compras_ativas = preparar_ordens_validas(
        ordens_compra,
        "compra"
    )

    # --------------------------------------------------------
    # 1.2 Selecionar e validar ordens de venda
    # --------------------------------------------------------

    vendas_ativas = preparar_ordens_validas(
        ordens_venda,
        "venda"
    )

    # --------------------------------------------------------
    # 1.3 Calcular demanda total
    # --------------------------------------------------------

    demanda_total = sum(
        (
            Decimal(str(ordem.quantidade_restante_kg))
            for ordem in compras_ativas
        ),
        Decimal("0")
    )

    # --------------------------------------------------------
    # 1.4 Calcular oferta total
    # --------------------------------------------------------

    oferta_total = sum(
        (
            Decimal(str(ordem.quantidade_restante_kg))
            for ordem in vendas_ativas
        ),
        Decimal("0")
    )

    # --------------------------------------------------------
    # 1.5 Identificar o melhor preço de compra
    # --------------------------------------------------------

    melhor_preco_compra = max(
        (
            Decimal(str(ordem.preco_limite_kg))
            for ordem in compras_ativas
        ),
        default=None
    )

    # --------------------------------------------------------
    # 1.6 Identificar o melhor preço de venda
    # --------------------------------------------------------

    melhor_preco_venda = min(
        (
            Decimal(str(ordem.preco_limite_kg))
            for ordem in vendas_ativas
        ),
        default=None
    )

    # --------------------------------------------------------
    # 1.7 Calcular o spread
    # --------------------------------------------------------

    spread = None

    if (
        melhor_preco_compra is not None
        and melhor_preco_venda is not None
    ):
        spread = melhor_preco_venda - melhor_preco_compra

    # --------------------------------------------------------
    # 1.8 Retornar os indicadores
    # --------------------------------------------------------

    return {
        "total_ordens_compra": len(compras_ativas),
        "total_ordens_venda": len(vendas_ativas),
        "demanda_total_kg": demanda_total,
        "oferta_total_kg": oferta_total,
        "melhor_preco_compra": melhor_preco_compra,
        "melhor_preco_venda": melhor_preco_venda,
        "spread": spread
    }


# ============================================================
# 2. CALCULAR INDICADORES DE NEGOCIAÇÃO POTENCIAL
# ============================================================

def calcular_indicadores_negociacao(ordens_compra, ordens_venda):
    """
    Calcula indicadores a partir da simulação de cruzamento.

    Nenhuma negociação é executada.
    Nenhuma ordem ou saldo é modificado.
    """

    # --------------------------------------------------------
    # 2.0 Validar a identidade global das ordens
    # --------------------------------------------------------

    validar_identidade_ordens(
        ordens_compra,
        ordens_venda
    )

    # --------------------------------------------------------
    # 2.1 Preparar ordens e executar a simulação
    # --------------------------------------------------------

    # Validar as ordens de compra

    compras_validas = preparar_ordens_validas(
        ordens_compra,
        "compra"
    )

    # Validar as ordens de venda

    vendas_validas = preparar_ordens_validas(
        ordens_venda,
        "venda"
    )

    # Executar a simulação somente com ordens válidas

    resultado = simular_cruzamento(
        compras_validas,
        vendas_validas
    )

    combinacoes = resultado["combinacoes"]

    volume_potencial = resultado["volume_potencial_kg"]

    # --------------------------------------------------------
    # 2.2 Calcular o valor financeiro potencial
    # --------------------------------------------------------

    valor_potencial = sum(
        (
            combinacao["quantidade_kg"]
            * combinacao["preco_execucao_kg"]
            for combinacao in combinacoes
        ),
        Decimal("0")
    )

    # --------------------------------------------------------
    # 2.3 Calcular o preço médio ponderado
    # --------------------------------------------------------

    preco_medio = None

    if volume_potencial > 0:
        preco_medio = valor_potencial / volume_potencial

    # --------------------------------------------------------
    # 2.4 Retornar os indicadores da simulação
    # --------------------------------------------------------

    return {
        "total_cruzamentos": len(combinacoes),
        "volume_potencial_kg": volume_potencial,
        "valor_potencial": valor_potencial,
        "preco_medio_potencial": preco_medio,
        "combinacoes": combinacoes
    }


# ============================================================
# FIM DO MÓDULO DE INDICADORES
# ORIGINTECH AMAZÔNIA
# ============================================================
