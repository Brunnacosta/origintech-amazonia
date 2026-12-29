from pathlib import Path
from dotenv import load_dotenv

# Carregar as configurações do ambiente
load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from sqlalchemy.exc import IntegrityError

from app import create_app
from app.extensions import db
from app.models import Usuario, Propriedade, Lote, Oferta, Ordem


# ============================================================
# FUNÇÃO PARA TESTAR O BLOQUEIO DE EXCLUSÃO
# ============================================================

def testar_bloqueio(descricao, registro, restricao_esperada):

    print(f"\nTeste: {descricao}")

    assert registro is not None, "Registro de teste não encontrado."

    try:
        # Solicitar a exclusão
        db.session.delete(registro)

        # Enviar a operação ao banco, sem confirmar
        db.session.flush()

    except IntegrityError as erro:

        db.session.rollback()

        restricao = getattr(
            getattr(erro.orig, "diag", None),
            "constraint_name",
            None
        )

        print(f"Restrição encontrada: {restricao}")

                # Aceitar uma ou várias restrições esperadas
        if isinstance(restricao_esperada, str):
            restricoes_validas = (restricao_esperada,)
        else:
            restricoes_validas = tuple(restricao_esperada)

        assert restricao in restricoes_validas, (
            f"Restrição inesperada: {restricao}"
        )

        print("✅ Exclusão bloqueada corretamente!")

    else:

        raise AssertionError(
            "A exclusão deveria ter sido bloqueada!"
        )

    finally:

        # Sempre desfazer a transação
        db.session.rollback()


# ============================================================
# EXECUTAR OS TESTES
# ============================================================

app = create_app()

with app.app_context():

    print("\n=== TESTE DE INTEGRIDADE DE EXCLUSÃO ===")

    # Executar somente no banco local de desenvolvimento
    url = db.engine.url

    assert url.database == "origintech"
    assert url.host in ("localhost", "127.0.0.1", "::1")

    # --------------------------------------------------------
    # TESTE 1 - PROPRIEDADE COM LOTES
    # --------------------------------------------------------

    propriedade = (
        Propriedade.query
        .join(Lote)
        .order_by(Propriedade.id)
        .first()
    )

    testar_bloqueio(
        "Excluir propriedade com lotes vinculados",
        propriedade,
        "lotes_propriedade_id_fkey"
    )

    # --------------------------------------------------------
    # TESTE 2 - LOTE COM OFERTA PAUSADA
    # --------------------------------------------------------

    lote_oferta = Lote.query.filter_by(
        codigo="LOTE-TESTE-BLOQUEIO"
    ).first()

    assert lote_oferta is not None

    assert Oferta.query.filter_by(
        lote_id=lote_oferta.id
    ).count() > 0

    assert Ordem.query.filter_by(
        lote_id=lote_oferta.id
    ).count() == 0

    testar_bloqueio(
        "Excluir lote com histórico de ofertas",
        lote_oferta,
        "ofertas_lote_id_fkey"
    )

    # --------------------------------------------------------
    # TESTE 3 - LOTE COM ORDEM CANCELADA
    # --------------------------------------------------------

    lote_ordem = Lote.query.filter_by(
        codigo="LOTE-TESTE-BOLSA"
    ).first()

    assert lote_ordem is not None

    assert Ordem.query.filter_by(
        lote_id=lote_ordem.id
    ).count() > 0

    assert Oferta.query.filter_by(
        lote_id=lote_ordem.id
    ).count() == 0

    testar_bloqueio(
        "Excluir lote com histórico de ordens",
        lote_ordem,
        "ordens_lote_id_fkey"
    )

        # --------------------------------------------------------
    # TESTE 4 - USUARIO COM PROPRIEDADE VINCULADA
    # --------------------------------------------------------

    produtor = db.session.get(Usuario, 3)

    assert produtor is not None
    assert produtor.tipo == "produtor"

    assert len(produtor.propriedades) > 0
    assert len(produtor.interesses_compra) == 0
    assert len(produtor.mensagens_enviadas) == 0

    assert Ordem.query.filter_by(
        usuario_id=produtor.id
    ).count() == 0

    testar_bloqueio(
        "Excluir produtor com propriedade vinculada",
        produtor,
        "propriedades_produtor_id_fkey"
    )

       # --------------------------------------------------------
    # TESTE 5 - COMPRADOR COM HISTORICO COMERCIAL
    # --------------------------------------------------------

    comprador = db.session.get(Usuario, 5)

    assert comprador is not None
    assert comprador.tipo == "comprador"

    assert len(comprador.interesses_compra) > 0
    assert len(comprador.mensagens_enviadas) > 0

    assert Ordem.query.filter_by(
        usuario_id=comprador.id
    ).count() > 0

    testar_bloqueio(
        "Excluir comprador com historico comercial",
        comprador,
        (
            "interesses_compra_comprador_id_fkey",
            "mensagens_negociacao_remetente_id_fkey",
            "ordens_usuario_id_fkey"
        )
    )

    print("\n✅ Todos os cinco testes foram aprovados!")
    print("Nenhuma exclusão foi confirmada no banco.")
