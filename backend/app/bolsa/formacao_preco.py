
# ============================================================
# ORIGINTECH AMAZÔNIA
# FORMAÇÃO DO PREÇO - SIMULAÇÃO SEGURA
# ============================================================

from decimal import Decimal, InvalidOperation


def calcular_preco_execucao(compra, venda):
    """
    Calcula um preço hipotético de execução.

    Regras:
    - Os preços devem ser positivos e válidos.
    - O preço de compra deve ser >= ao preço de venda.
    - A ordem mais antiga define o preço.
    - Em empate de horário, o menor ID tem prioridade.

    Não executa negociações nem altera o banco.
    """

    # 1. Converter e validar os preços
    try:
        preco_compra = Decimal(
            str(compra.preco_limite_kg)
        )

        preco_venda = Decimal(
            str(venda.preco_limite_kg)
        )

        if (
            not preco_compra.is_finite()
            or not preco_venda.is_finite()
            or preco_compra <= 0
            or preco_venda <= 0
        ):
            return None

    except (InvalidOperation, ValueError, TypeError):
        return None

    # 2. Verificar compatibilidade
    if preco_compra < preco_venda:
        return None

    # 3. Definir prioridade por horário e ID
    prioridade_compra = (
        compra.criado_em,
        compra.id
    )

    prioridade_venda = (
        venda.criado_em,
        venda.id
    )

    # 4. A ordem mais antiga define o preço
    if prioridade_compra < prioridade_venda:
        return preco_compra

    return preco_venda
