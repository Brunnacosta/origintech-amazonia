
# ============================================================
# ORIGINTECH AMAZÔNIA
# CONSULTA DE ORDENS REAIS DA BOLSA DO CACAU
# ============================================================

from pathlib import Path
from dotenv import load_dotenv

# Carregar configurações antes de importar a aplicação
load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from app import create_app
from app.models import Ordem
from app.bolsa.cruzamento import simular_cruzamento


# Criar a aplicação Flask
app = create_app()


# Usar o contexto da aplicação
with app.app_context():

    print("\n=== ORIGINTECH AMAZÔNIA ===")
    print("CONSULTA DE ORDENS REAIS\n")

    # Consultar ordens de compra disponíveis
    compras = (
        Ordem.query
        .filter(
            Ordem.tipo == "compra",
            Ordem.status.in_(["aberta", "parcial"]),
            Ordem.quantidade_restante_kg > 0
        )
        .order_by(
            Ordem.preco_limite_kg.desc(),
            Ordem.criado_em.asc(),
            Ordem.id.asc()
        )
        .all()
    )

    # Consultar ordens de venda disponíveis
    vendas = (
        Ordem.query
        .filter(
            Ordem.tipo == "venda",
            Ordem.status.in_(["aberta", "parcial"]),
            Ordem.quantidade_restante_kg > 0
        )
        .order_by(
            Ordem.preco_limite_kg.asc(),
            Ordem.criado_em.asc(),
            Ordem.id.asc()
        )
        .all()
    )

    # Mostrar compras
    print("LIVRO DE COMPRAS")

    if not compras:
        print("Nenhuma ordem de compra ativa.")

    for ordem in compras:
        print(
            f"Compra #{ordem.id} | "
            f"{ordem.quantidade_restante_kg} kg | "
            f"R$ {ordem.preco_limite_kg}/kg"
        )

    # Mostrar vendas
    print("\nLIVRO DE VENDAS")

    if not vendas:
        print("Nenhuma ordem de venda ativa.")

    for ordem in vendas:
        print(
            f"Venda #{ordem.id} | "
            f"{ordem.quantidade_restante_kg} kg | "
            f"R$ {ordem.preco_limite_kg}/kg"
        )

    print("\nCONSULTA FINALIZADA")
    print("Nenhuma negociação foi executada.")
    print("Nenhuma ordem foi modificada.")



    # ========================================================
    # SIMULAR CRUZAMENTO DAS ORDENS CONSULTADAS
    # ========================================================

    print("\n=== SIMULAÇÃO DE CRUZAMENTO ===")

    resultado = simular_cruzamento(compras, vendas)

    if not resultado["combinacoes"]:
        print("Nenhuma combinação disponível para negociação.")

    else:
        for combinacao in resultado["combinacoes"]:
            print(
                f"Compra #{combinacao['compra_id']} "
                f"x Venda #{combinacao['venda_id']} | "
                f"{combinacao['quantidade_kg']} kg",
                f"Preço hipotético: "
                f"R$ {combinacao['preco_execucao_kg']:.2f}/kg"
            )

    print(
        "\nVolume potencial:",
        resultado["volume_potencial_kg"],
        "kg"
    )

    print("Simulação finalizada sem executar negociações.")
