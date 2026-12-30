# ============================================================
# ORIGINTECH AMAZÔNIA
# MÓDULO DE INTELIGÊNCIA DO PRODUTOR
# ============================================================

from decimal import Decimal

from sqlalchemy.orm import selectinload

from sqlalchemy import func

from app.extensions import db

from app.models import (
    Propriedade,
    Lote,
    Oferta,
    InteresseCompra,
    Ordem
)

from app.estoque import calcular_quantidade_reservada
# ============================================================
# 1. INDICADORES DE PRODUÇÃO
# ============================================================

def calcular_indicadores_producao(produtor_id):
    """
    Calcula os indicadores de propriedades e lotes
    pertencentes ao produtor informado.

    Não modifica registros no banco de dados.
    """

    # Validar o identificador do produtor
    if type(produtor_id) is not int or produtor_id <= 0:
        raise ValueError("Identificador de produtor inválido.")

    # Buscar exclusivamente as propriedades do produtor
    propriedades = (
        Propriedade.query
        .options(
            selectinload(Propriedade.lotes)
        )
        .filter(
            Propriedade.produtor_id == produtor_id
        )
        .order_by(Propriedade.id.asc())
        .all()
    )

     # --------------------------------------------------------
    # 1.1 Inicializar os indicadores
    # --------------------------------------------------------

    total_propriedades = len(propriedades)

    total_lotes = 0

    quantidade_total_kg = Decimal("0")

    propriedades_com_lotes = 0

    propriedades_sem_lotes = 0

    # --------------------------------------------------------
    # 1.2 Percorrer as propriedades
    # --------------------------------------------------------

    for propriedade in propriedades:

        if propriedade.lotes:
            propriedades_com_lotes += 1
        else:
            propriedades_sem_lotes += 1

        total_lotes += len(propriedade.lotes)

        # ----------------------------------------------------
        # 1.3 Calcular a quantidade cadastrada
        # ----------------------------------------------------

        for lote in propriedade.lotes:

            quantidade = Decimal(
                str(lote.quantidade_kg)
            )

            if not quantidade.is_finite() or quantidade < 0:
                raise ValueError(
                    f"Quantidade inválida no lote #{lote.id}."
                )

            quantidade_total_kg += quantidade


    # --------------------------------------------------------
    # 1.4 Retornar os indicadores
    # --------------------------------------------------------

    return {
        "total_propriedades": total_propriedades,
        "total_lotes": total_lotes,
        "quantidade_total_kg": quantidade_total_kg,
        "propriedades_com_lotes": propriedades_com_lotes,
        "propriedades_sem_lotes": propriedades_sem_lotes
    }

# ============================================================
# 2. INDICADORES DE ESTOQUE
# ============================================================

def calcular_indicadores_estoque(produtor_id):
    """
    Calcula os indicadores de estoque do produtor.

    Considera as reservas do Marketplace e da Bolsa.

    Não altera lotes, ofertas ou ordens.
    """

    if type(produtor_id) is not int or produtor_id <= 0:
        raise ValueError("Identificador de produtor inválido.")

    propriedades = (
        Propriedade.query
        .options(
            selectinload(Propriedade.lotes)
        )
        .filter(
            Propriedade.produtor_id == produtor_id
        )
        .order_by(Propriedade.id.asc())
        .all()
    )

    # --------------------------------------------------------
    # 2.1 Inicializar os indicadores
    # --------------------------------------------------------

    estoque_total = Decimal("0")

    estoque_reservado = Decimal("0")

    estoque_disponivel = Decimal("0")

    # --------------------------------------------------------
    # 2.2 Percorrer os lotes do produtor
    # --------------------------------------------------------

    for propriedade in propriedades:

        for lote in propriedade.lotes:

            quantidade_total = Decimal(
                str(lote.quantidade_kg)
            )

            quantidade_reservada = (
                calcular_quantidade_reservada(lote)
            )

            # Validar a quantidade cadastrada

            if (
                not quantidade_total.is_finite()
                or quantidade_total < 0
            ):
                raise ValueError(
                    f"Estoque inválido no lote #{lote.id}."
                )

            # Validar as reservas

            if (
                not quantidade_reservada.is_finite()
                or quantidade_reservada < 0
            ):
                raise ValueError(
                    f"Reserva inválida no lote #{lote.id}."
                )

            # Impedir reservas superiores ao estoque

            if quantidade_reservada > quantidade_total:

                raise ValueError(
                    f"Reserva superior ao estoque "
                    f"do lote #{lote.id}."
                )

            # Calcular o saldo disponível

            saldo_disponivel = (
                quantidade_total - quantidade_reservada
            )

            # Acumular os indicadores

            estoque_total += quantidade_total

            estoque_reservado += quantidade_reservada

            estoque_disponivel += saldo_disponivel

    # --------------------------------------------------------
    # 2.3 Calcular os percentuais do estoque
    # --------------------------------------------------------

    percentual_reservado = Decimal("0")

    percentual_disponivel = Decimal("0")

    if estoque_total > 0:

        percentual_reservado = (
            estoque_reservado
            / estoque_total
            * Decimal("100")
        )

        percentual_disponivel = (
            estoque_disponivel
            / estoque_total
            * Decimal("100")
        )

    # --------------------------------------------------------
    # 2.4 Retornar os indicadores de estoque
    # --------------------------------------------------------

    return {
        "estoque_total_kg": estoque_total,
        "estoque_reservado_kg": estoque_reservado,
        "estoque_disponivel_kg": estoque_disponivel,
        "percentual_reservado": percentual_reservado,
        "percentual_disponivel": percentual_disponivel
    }

# ============================================================
# 3. INDICADORES COMERCIAIS DO PRODUTOR
# ============================================================

def calcular_indicadores_comerciais(produtor_id):
    """
    Calcula os indicadores comerciais do produtor.

    Considera:
    - Ofertas do Marketplace.
    - Interesses de compra recebidos.
    - Ordens de venda da Bolsa.

    Não modifica registros no banco de dados.
    """

    if type(produtor_id) is not int or produtor_id <= 0:
        raise ValueError(
            "Identificador de produtor inválido."
        )

    # --------------------------------------------------------
    # 3.1 Ofertas do Marketplace
    # --------------------------------------------------------

    ofertas_por_status = (
        db.session.query(
            Oferta.status,
            func.count(Oferta.id)
        )
        .join(
            Lote,
            Oferta.lote_id == Lote.id
        )
        .join(
            Propriedade,
            Lote.propriedade_id == Propriedade.id
        )
        .filter(
            Propriedade.produtor_id == produtor_id
        )
        .group_by(Oferta.status)
        .all()
    )

    ofertas = dict(ofertas_por_status)

    total_ofertas = sum(ofertas.values())


    # --------------------------------------------------------
    # 3.2 Interesses de compra recebidos
    # --------------------------------------------------------

    interesses_por_status = (
        db.session.query(
            InteresseCompra.status,
            func.count(InteresseCompra.id)
        )
        .join(
            Oferta,
            InteresseCompra.oferta_id == Oferta.id
        )
        .join(
            Lote,
            Oferta.lote_id == Lote.id
        )
        .join(
            Propriedade,
            Lote.propriedade_id == Propriedade.id
        )
        .filter(
            Propriedade.produtor_id == produtor_id
        )
        .group_by(InteresseCompra.status)
        .all()
    )

    interesses = dict(interesses_por_status)

    total_interesses = sum(interesses.values())

    # --------------------------------------------------------
    # 3.3 Ordens de venda da Bolsa
    # --------------------------------------------------------

    ordens_por_status = (
        db.session.query(
            Ordem.status,
            func.count(Ordem.id),
            func.sum(Ordem.quantidade_restante_kg)
        )
        .join(
            Lote,
            Ordem.lote_id == Lote.id
        )
        .join(
            Propriedade,
            Lote.propriedade_id == Propriedade.id
        )
        .filter(
            Ordem.usuario_id == produtor_id,
            Propriedade.produtor_id == produtor_id,
            Ordem.tipo == "venda"
        )
        .group_by(Ordem.status)
        .all()
    )

    # --------------------------------------------------------
    # 3.4 Organizar as ordens e calcular o volume ativo
    # --------------------------------------------------------

    ordens = {}

    volume_ativo_bolsa = Decimal("0")

    for status, quantidade_ordens, volume in ordens_por_status:

        ordens[status] = quantidade_ordens

        if status in ("aberta", "parcial"):

            volume_decimal = Decimal(str(volume))

            if (
                not volume_decimal.is_finite()
                or volume_decimal < 0
            ):
                raise ValueError(
                    "Volume inválido nas ordens de venda."
                )

            volume_ativo_bolsa += volume_decimal

    total_ordens_venda = sum(ordens.values())

    return {
        # MARKETPLACE
        "total_ofertas": total_ofertas,
        "ofertas_ativas": ofertas.get("ativa", 0),
        "ofertas_pausadas": ofertas.get("pausada", 0),
        "ofertas_encerradas": ofertas.get("encerrada", 0),
        "ofertas_vendidas": ofertas.get("vendida", 0),

        # INTERESSES DE COMPRA
        "total_interesses": total_interesses,
        "interesses_pendentes": interesses.get("pendente", 0),
        "interesses_respondidos": interesses.get("respondido", 0),
        "interesses_recusados": interesses.get("recusado", 0),
        "interesses_cancelados": interesses.get("cancelado", 0),

        # BOLSA DIGITAL DO CACAU
        "total_ordens_venda": total_ordens_venda,
        "ordens_venda_abertas": ordens.get("aberta", 0),
        "ordens_venda_parciais": ordens.get("parcial", 0),
        "ordens_venda_executadas": ordens.get("executada", 0),
        "ordens_venda_canceladas": ordens.get("cancelada", 0),
        "volume_ativo_bolsa_kg": volume_ativo_bolsa
    }
