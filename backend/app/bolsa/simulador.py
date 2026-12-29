
# ============================================================
# ORIGINTECH AMAZÔNIA
# SIMULADOR DO MOTOR DE NEGOCIAÇÃO
# ============================================================

from decimal import Decimal, InvalidOperation


def simular_negociacao(compra, venda):
    """
    Verifica se duas ordens são compatíveis.

    IMPORTANTE:
    Esta função não altera o banco de dados,
    não movimenta estoque e não executa negociações.
    """

    # 1. Confirmar os tipos das ordens
    if compra.tipo != "compra" or venda.tipo != "venda":
        return {
            "compativel": False,
            "motivo": "Os tipos das ordens são inválidos."
        }

    # 2. Verificar se estão ativas
    status_validos = ("aberta", "parcial")

    if (
        compra.status not in status_validos
        or venda.status not in status_validos
    ):
        return {
            "compativel": False,
            "motivo": "Uma das ordens não está ativa."
        }

    # 3. Impedir negociação consigo mesmo
    if compra.usuario_id == venda.usuario_id:
        return {
            "compativel": False,
            "motivo": "O usuário não pode negociar consigo mesmo."
        }

    # 4. Validar quantidades e preços
    try:
        quantidade_compra = Decimal(
            str(compra.quantidade_restante_kg)
        )

        quantidade_venda = Decimal(
            str(venda.quantidade_restante_kg)
        )

        preco_compra = Decimal(
            str(compra.preco_limite_kg)
        )

        preco_venda = Decimal(
            str(venda.preco_limite_kg)
        )

        valores = (
            quantidade_compra,
            quantidade_venda,
            preco_compra,
            preco_venda
        )

        if any(
            not valor.is_finite() or valor <= 0
            for valor in valores
        ):
            raise ValueError("Valores inválidos")

    except (InvalidOperation, ValueError, TypeError):
        return {
            "compativel": False,
            "motivo": "Quantidade ou preço inválido."
        }

    # 5. Verificar compatibilidade de preços
    if preco_compra < preco_venda:
        return {
            "compativel": False,
            "motivo": "O preço de compra é inferior ao preço de venda."
        }

    # 6. Calcular a quantidade potencial
    quantidade_compativel = min(
        quantidade_compra,
        quantidade_venda
    )

    # 7. Retornar o resultado da simulação
    return {
        "compativel": True,
        "motivo": "Ordens compatíveis em preço e quantidade.",
        "quantidade_kg": quantidade_compativel,
        "preco_maximo_compra": preco_compra,
        "preco_minimo_venda": preco_venda
    }
