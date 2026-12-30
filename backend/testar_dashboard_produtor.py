# ============================================================
# ORIGINTECH AMAZÔNIA
# TESTES DO DASHBOARD DO PRODUTOR
# ============================================================

from dotenv import load_dotenv

load_dotenv(override=True)

from unittest.mock import patch

from app import create_app

from app.models import Oferta, InteresseCompra, Ordem

from app.models import Usuario, Propriedade, Lote

from app.dashboard.indicadores_produtor import (
    calcular_indicadores_producao,
    calcular_indicadores_estoque,
    calcular_indicadores_comerciais
)

from app.estoque import (
    calcular_quantidade_reservada,
    calcular_saldo_disponivel
)

from decimal import Decimal


app = create_app()

# ============================================================
# TESTE 1 - INDICADORES DE PRODUÇÃO
# ============================================================

with app.app_context():

    print("\n" + "=" * 60)
    print("TESTE 1 - INDICADORES DE PRODUÇÃO")
    print("=" * 60)

    produtores = (
        Usuario.query
        .filter_by(tipo="produtor")
        .order_by(Usuario.id.asc())
        .all()
    )

    assert produtores, "Nenhum produtor encontrado para o teste."

    for produtor in produtores:

        indicadores = calcular_indicadores_producao(
            produtor.id
        )

        print("\n" + "-" * 50)
        print(f"Produtor ID: {produtor.id}")
        print("-" * 50)

        for chave, valor in indicadores.items():
            print(f"{chave}: {valor}")

        # Conferência independente das propriedades

        total_propriedades_banco = (
            Propriedade.query
            .filter_by(produtor_id=produtor.id)
            .count()
        )

        # Conferência independente dos lotes

        lotes_banco = (
            Lote.query
            .join(
                Propriedade,
                Lote.propriedade_id == Propriedade.id
            )
            .filter(
                Propriedade.produtor_id == produtor.id
            )
            .all()
        )

        quantidade_banco = sum(
            (
                Decimal(str(lote.quantidade_kg))
                for lote in lotes_banco
            ),
            Decimal("0")
        )

        propriedades_com_lotes = len({
            lote.propriedade_id
            for lote in lotes_banco
        })

        # Validar os indicadores calculados

        assert (
            indicadores["total_propriedades"]
            == total_propriedades_banco
        )

        assert (
            indicadores["total_lotes"]
            == len(lotes_banco)
        )

        assert (
            indicadores["quantidade_total_kg"]
            == quantidade_banco
        )

        assert (
            indicadores["propriedades_com_lotes"]
            == propriedades_com_lotes
        )

        assert (
            indicadores["propriedades_sem_lotes"]
            == total_propriedades_banco - propriedades_com_lotes
        )

        print("✅ Indicadores consistentes!")

    print("\n" + "=" * 60)
    print("✅ Teste 1 aprovado!")
    print("✅ Indicadores conferidos com o banco!")
    print("✅ Nenhuma alteração solicitada no banco!")
    print("=" * 60)

# ============================================================
# TESTE 2 - INDICADORES DE ESTOQUE
# ============================================================

with app.app_context():

    print("\n" + "=" * 60)
    print("TESTE 2 - INDICADORES DE ESTOQUE")
    print("=" * 60)

    produtores = (
        Usuario.query
        .filter_by(tipo="produtor")
        .order_by(Usuario.id.asc())
        .all()
    )

    assert produtores, "Nenhum produtor encontrado."

    for produtor in produtores:

        indicadores = calcular_indicadores_estoque(
            produtor.id
        )

        print("\n" + "-" * 50)
        print(f"Produtor ID: {produtor.id}")
        print("-" * 50)

        for chave, valor in indicadores.items():
            print(f"{chave}: {valor}")

        # Consultar os lotes do produtor

        lotes = (
            Lote.query
            .join(
                Propriedade,
                Lote.propriedade_id == Propriedade.id
            )
            .filter(
                Propriedade.produtor_id == produtor.id
            )
            .all()
        )

        total_esperado = Decimal("0")
        reservado_esperado = Decimal("0")
        disponivel_esperado = Decimal("0")

        for lote in lotes:

            total_esperado += Decimal(
                str(lote.quantidade_kg)
            )

            reservado_esperado += (
                calcular_quantidade_reservada(lote)
            )

            disponivel_esperado += (
                calcular_saldo_disponivel(lote)
            )

        # Conferir estoque total

        assert (
            indicadores["estoque_total_kg"]
            == total_esperado
        )

        # Conferir estoque reservado

        assert (
            indicadores["estoque_reservado_kg"]
            == reservado_esperado
        )

        # Conferir estoque disponível

        assert (
            indicadores["estoque_disponivel_kg"]
            == disponivel_esperado
        )

        # Garantir a integridade do estoque

        assert (
            indicadores["estoque_reservado_kg"]
            + indicadores["estoque_disponivel_kg"]
            == indicadores["estoque_total_kg"]
        )

        assert indicadores["estoque_disponivel_kg"] >= 0
        assert indicadores["estoque_reservado_kg"] >= 0

        # Conferir percentuais do estoque

        if total_esperado > 0:

            percentual_reservado = (
                reservado_esperado
                / total_esperado
                * Decimal("100")
            )

            percentual_disponivel = (
                disponivel_esperado
                / total_esperado
                * Decimal("100")
            )

            assert (
                indicadores["percentual_reservado"]
                == percentual_reservado
            )

            assert (
                indicadores["percentual_disponivel"]
                == percentual_disponivel
            )

        else:

            assert indicadores["percentual_reservado"] == 0

            assert indicadores["percentual_disponivel"] == 0

        print("✅ Estoque total validado!")
        print("✅ Reservas validadas!")
        print("✅ Saldo disponível validado!")
        print("✅ Percentuais validados!")

    print("\n" + "=" * 60)
    print("✅ Teste 2 aprovado!")
    print("✅ Indicadores de estoque consistentes!")
    print("✅ Nenhuma alteração solicitada no banco!")
    print("=" * 60)

# ============================================================
# TESTE 3 - INDICADORES COMERCIAIS
# ============================================================

with app.app_context():

    print("\n" + "=" * 60)
    print("TESTE 3 - INDICADORES COMERCIAIS")
    print("=" * 60)

    produtores = (
        Usuario.query
        .filter_by(tipo="produtor")
        .order_by(Usuario.id.asc())
        .all()
    )

    assert produtores, "Nenhum produtor encontrado."

    for produtor in produtores:

        indicadores = calcular_indicadores_comerciais(
            produtor.id
        )

        print("\n" + "-" * 50)
        print(f"Produtor ID: {produtor.id}")
        print("-" * 50)

        for chave, valor in indicadores.items():
            print(f"{chave}: {valor}")

        # Identificar os lotes do produtor

        ids_lotes = [
            lote.id
            for propriedade in produtor.propriedades
            for lote in propriedade.lotes
        ]

        # Consultar as ofertas

        ofertas = (
            Oferta.query
            .filter(Oferta.lote_id.in_(ids_lotes))
            .all()
        )

        ids_ofertas = [
            oferta.id for oferta in ofertas
        ]

        # Consultar os interesses recebidos

        interesses = (
            InteresseCompra.query
            .filter(
                InteresseCompra.oferta_id.in_(ids_ofertas)
            )
            .all()
        )

        # Consultar as ordens de venda

        ordens = (
            Ordem.query
            .filter(
                Ordem.usuario_id == produtor.id,
                Ordem.tipo == "venda",
                Ordem.lote_id.in_(ids_lotes)
            )
            .all()
        )

        # Calcular o volume ativo esperado

        volume_esperado = sum(
            (
                Decimal(str(ordem.quantidade_restante_kg))
                for ordem in ordens
                if ordem.status in ("aberta", "parcial")
            ),
            Decimal("0")
        )

        # Validar ofertas do Marketplace

        assert indicadores["total_ofertas"] == len(ofertas)

        for status, chave in [
            ("ativa", "ofertas_ativas"),
            ("pausada", "ofertas_pausadas"),
            ("encerrada", "ofertas_encerradas"),
            ("vendida", "ofertas_vendidas")
        ]:

            esperado = sum(
                1 for oferta in ofertas
                if oferta.status == status
            )

            assert indicadores[chave] == esperado, (
                f"Erro no indicador {chave}"
            )

        print("✅ Ofertas validadas!")

        # Validar interesses de compra

        assert (
            indicadores["total_interesses"]
            == len(interesses)
        )

        for status, chave in [
            ("pendente", "interesses_pendentes"),
            ("respondido", "interesses_respondidos"),
            ("recusado", "interesses_recusados"),
            ("cancelado", "interesses_cancelados")
        ]:

            esperado = sum(
                1 for interesse in interesses
                if interesse.status == status
            )

            assert indicadores[chave] == esperado, (
                f"Erro no indicador {chave}"
            )

        print("✅ Interesses validados!")

        # Validar ordens da Bolsa

        assert (
            indicadores["total_ordens_venda"]
            == len(ordens)
        )

        for status, chave in [
            ("aberta", "ordens_venda_abertas"),
            ("parcial", "ordens_venda_parciais"),
            ("executada", "ordens_venda_executadas"),
            ("cancelada", "ordens_venda_canceladas")
        ]:

            esperado = sum(
                1 for ordem in ordens
                if ordem.status == status
            )

            assert indicadores[chave] == esperado, (
                f"Erro no indicador {chave}"
            )

        assert (
            indicadores["volume_ativo_bolsa_kg"]
            == volume_esperado
        )

        print("✅ Ordens de venda validadas!")
        print("✅ Volume ativo da Bolsa validado!")

    print("\n" + "=" * 60)
    print("✅ Teste 3 aprovado!")
    print("✅ Indicadores comerciais consistentes!")
    print("✅ Marketplace conferido!")
    print("✅ Interesses de compra conferidos!")
    print("✅ Bolsa do Cacau conferida!")
    print("✅ Nenhuma alteração solicitada no banco!")
    print("=" * 60)

# ============================================================
# TESTE 4 - ISOLAMENTO ENTRE PRODUTORES
# ============================================================

with app.app_context():

    print("\n" + "=" * 60)
    print("TESTE 4 - ISOLAMENTO ENTRE PRODUTORES")
    print("=" * 60)

    produtores = Usuario.query.filter_by(
        tipo="produtor"
    ).all()

    com_lotes = []
    sem_lotes = []

    for produtor in produtores:

        if any(p.lotes for p in produtor.propriedades):
            com_lotes.append(produtor)
        else:
            sem_lotes.append(produtor)

    assert com_lotes, "Nenhum produtor com lotes."
    assert sem_lotes, "Nenhum produtor sem lotes."

    produtor_principal = com_lotes[0]

    producao_original = calcular_indicadores_producao(
        produtor_principal.id
    )

    estoque_original = calcular_indicadores_estoque(
        produtor_principal.id
    )

    comercial_original = calcular_indicadores_comerciais(
        produtor_principal.id
    )

    assert producao_original["total_lotes"] > 0

    print(f"Produtor de referência: {produtor_principal.id}")
    print("✅ Indicadores originais registrados!")

    for produtor in sem_lotes:

        producao = calcular_indicadores_producao(
            produtor.id
        )

        estoque = calcular_indicadores_estoque(
            produtor.id
        )

        comercial = calcular_indicadores_comerciais(
            produtor.id
        )

        assert producao["total_lotes"] == 0
        assert producao["quantidade_total_kg"] == 0

        assert producao["total_propriedades"] == len(
            produtor.propriedades
        )

        assert all(valor == 0 for valor in estoque.values())
        assert all(valor == 0 for valor in comercial.values())

        print(f"✅ Produtor {produtor.id}: dados isolados!")

    assert calcular_indicadores_producao(
        produtor_principal.id
    ) == producao_original

    assert calcular_indicadores_estoque(
        produtor_principal.id
    ) == estoque_original

    assert calcular_indicadores_comerciais(
        produtor_principal.id
    ) == comercial_original

    print("✅ Indicadores originais preservados!")

    print("\n" + "=" * 60)
    print("✅ Teste 4 aprovado!")
    print("✅ Isolamento dos indicadores validado!")
    print("✅ Nenhuma alteração solicitada no banco!")
    print("=" * 60)

# ============================================================
# TESTE 5 - INCONSISTÊNCIAS DE ESTOQUE
# ============================================================

with app.app_context():

    print("\n" + "=" * 60)
    print("TESTE 5 - INCONSISTÊNCIAS DE ESTOQUE")
    print("=" * 60)

    produtores = Usuario.query.filter_by(
        tipo="produtor"
    ).all()

    produtor = next(
        (
            p for p in produtores
            if any(prop.lotes for prop in p.propriedades)
        ),
        None
    )

    assert produtor is not None

    estoque_original = calcular_indicadores_estoque(
        produtor.id
    )

    cenarios = [
        (
            "Reserva negativa",
            lambda lote: Decimal("-10"),
            "Reserva inválida"
        ),
        (
            "Reserva NaN",
            lambda lote: Decimal("NaN"),
            "Reserva inválida"
        ),
        (
            "Reserva infinita",
            lambda lote: Decimal("Infinity"),
            "Reserva inválida"
        ),
        (
            "Reserva superior ao estoque",
            lambda lote: Decimal(str(lote.quantidade_kg))
            + Decimal("1"),
            "Reserva superior ao estoque"
        )
    ]

    for nome, simulacao, mensagem in cenarios:

        print(f"\nCenário: {nome}")

        with patch(
            "app.dashboard.indicadores_produtor."
            "calcular_quantidade_reservada",
            side_effect=simulacao
        ):

            try:
                calcular_indicadores_estoque(produtor.id)

            except ValueError as erro:

                assert mensagem in str(erro)

                print(f"Inconsistência: {erro}")
                print("✅ Bloqueio realizado corretamente!")

            else:

                raise AssertionError(
                    f"Inconsistência não bloqueada: {nome}"
                )

    estoque_atual = calcular_indicadores_estoque(
        produtor.id
    )

    assert estoque_atual == estoque_original

    print("\n" + "=" * 60)
    print("✅ Teste 5 aprovado!")
    print("✅ Quatro inconsistências bloqueadas!")
    print("✅ Estoque original preservado!")
    print("✅ Nenhuma alteração solicitada no banco!")
    print("=" * 60)
