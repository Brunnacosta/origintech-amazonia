
from decimal import Decimal

from sqlalchemy import func

from app.extensions import db
from app.models import Oferta, Ordem


# ============================================================
# 1. CALCULAR QUANTIDADE RESERVADA
# ============================================================

def calcular_quantidade_reservada(lote):
    """
    Calcula a quantidade total reservada no Marketplace
    e nas ordens de venda abertas ou parciais da Bolsa.
    """

    # Reservas do Marketplace
    reservado_marketplace = (
        db.session.query(
            func.coalesce(
                func.sum(Oferta.quantidade_disponivel_kg),
                0
            )
        )
        .filter(
            Oferta.lote_id == lote.id,
            Oferta.status == "ativa"
        )
        .scalar()
    )

    # Reservas da Bolsa do Cacau
    reservado_bolsa = (
        db.session.query(
            func.coalesce(
                func.sum(Ordem.quantidade_restante_kg),
                0
            )
        )
        .filter(
            Ordem.lote_id == lote.id,
            Ordem.tipo == "venda",
            Ordem.status.in_(["aberta", "parcial"])
        )
        .scalar()
    )

    # Somar as reservas dos dois módulos
    quantidade_reservada = (
        Decimal(str(reservado_marketplace))
        + Decimal(str(reservado_bolsa))
    )

    return quantidade_reservada


# ============================================================
# 2. CALCULAR SALDO DISPONÍVEL
# ============================================================

def calcular_saldo_disponivel(lote):
    """
    Calcula o saldo disponível para novas ofertas
    ou ordens de venda.

    Não representa ainda um estoque físico definitivo:
    vendas concluídas precisarão de controle próprio.
    """

    quantidade_total = Decimal(str(lote.quantidade_kg))

    quantidade_reservada = calcular_quantidade_reservada(lote)

    saldo = quantidade_total - quantidade_reservada

    return max(saldo, Decimal("0"))
