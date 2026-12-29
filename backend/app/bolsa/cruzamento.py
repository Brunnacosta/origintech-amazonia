
# ============================================================
# ORIGINTECH AMAZÔNIA
# MOTOR DE CRUZAMENTO - SIMULAÇÃO SEGURA
# ============================================================

from decimal import Decimal

from app.bolsa.simulador import simular_negociacao

from app.bolsa.formacao_preco import calcular_preco_execucao


# ============================================================
# EVITAR ORDENS DUPLICADAS
# ============================================================


def remover_ordens_duplicadas(ordens):
    """
    Remove ocorrências repetidas de uma mesma ordem.

    Se duas ocorrências com o mesmo ID tiverem
    informações diferentes, interrompe a simulação.

    Não modifica as ordens originais.
    """

    ordens_unicas = []
    ordens_por_id = {}

    for ordem in ordens:

        # Dados relevantes para identificar conflitos
        dados = (
            ordem.tipo,
            ordem.status,
            ordem.usuario_id,
            Decimal(str(ordem.quantidade_restante_kg)),
            Decimal(str(ordem.preco_limite_kg)),
            ordem.criado_em
        )

        if ordem.id in ordens_por_id:

            if ordens_por_id[ordem.id] != dados:
                raise ValueError(
                    f"Dados conflitantes para a ordem #{ordem.id}."
                )

            # Duplicata idêntica: ignorar
            continue

        ordens_por_id[ordem.id] = dados
        ordens_unicas.append(ordem)

    return ordens_unicas


def simular_cruzamento(ordens_compra, ordens_venda):
    """
    Simula o cruzamento de várias ordens.

    IMPORTANTE:
    - Não altera as ordens originais.
    - Não grava informações no banco.
    - Não executa negociações.
    - Controla os saldos somente na memória.
    """

    # Remover ocorrências repetidas antes de simular
    ordens_compra = remover_ordens_duplicadas(ordens_compra)
    ordens_venda = remover_ordens_duplicadas(ordens_venda)

    # 1. Selecionar ordens ativas
    compras = [
        ordem for ordem in ordens_compra
        if ordem.tipo == "compra"
        and ordem.status in ("aberta", "parcial")
    ]

    vendas = [
        ordem for ordem in ordens_venda
        if ordem.tipo == "venda"
        and ordem.status in ("aberta", "parcial")
    ]

    # 2. Organizar por preço e horário
    compras.sort(
        key=lambda ordem: (
            -ordem.preco_limite_kg,
            ordem.criado_em,
            ordem.id
        )
    )

    vendas.sort(
        key=lambda ordem: (
            ordem.preco_limite_kg,
            ordem.criado_em,
            ordem.id
        )
    )

    # 3. Criar saldos separados das ordens originais
    saldos_compra = {
        ordem.id: Decimal(str(ordem.quantidade_restante_kg))
        for ordem in compras
    }

    saldos_venda = {
        ordem.id: Decimal(str(ordem.quantidade_restante_kg))
        for ordem in vendas
    }

    combinacoes = []
    volume_potencial = Decimal("0")

    # 4. Procurar combinações compatíveis
    for compra in compras:

        for venda in vendas:

            saldo_compra = saldos_compra[compra.id]
            saldo_venda = saldos_venda[venda.id]

            if saldo_compra <= 0:
                break

            if saldo_venda <= 0:
                continue

            # Reutilizar nossas regras já testadas
            resultado = simular_negociacao(compra, venda)

            if not resultado["compativel"]:
                continue

            # Considerar somente o saldo ainda disponível
            quantidade = min(saldo_compra, saldo_venda)

            # Calcular preço hipotético de execução
            preco_execucao = calcular_preco_execucao(
                compra,
                venda
            )

            # Não simular negociação sem preço válido
            if preco_execucao is None:
                continue


            # Registrar apenas a combinação simulada
            combinacoes.append({
                "compra_id": compra.id,
                "venda_id": venda.id,
                "quantidade_kg": quantidade,
                "preco_execucao_kg": preco_execucao,
            })

            volume_potencial += quantidade

            # 5. Atualizar apenas os saldos em memória
            saldos_compra[compra.id] -= quantidade
            saldos_venda[venda.id] -= quantidade

    # 6. Devolver os resultados
    return {
        "combinacoes": combinacoes,
        "volume_potencial_kg": volume_potencial,
        "saldos_compra": saldos_compra,
        "saldos_venda": saldos_venda
    }
