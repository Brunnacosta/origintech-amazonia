from dotenv import load_dotenv

load_dotenv(override=True)

from flask import template_rendered
from unittest.mock import patch
from urllib.parse import urlsplit

from app import create_app
from app.models import Usuario

from app.dashboard.indicadores_produtor import (
    calcular_indicadores_producao,
    calcular_indicadores_estoque,
    calcular_indicadores_comerciais
)

app = create_app()
app.config["TESTING"] = True

def consultar_dashboard(usuario_id=None, consulta=""):

    renderizacoes = []

    def registrar(sender, template, context, **extra):
        renderizacoes.append(
            (template.name, dict(context))
        )

    cliente = app.test_client()

    if usuario_id is not None:

        with cliente.session_transaction() as sessao:
            sessao["_user_id"] = str(usuario_id)
            sessao["_fresh"] = True

    with template_rendered.connected_to(registrar, app):

        resposta = cliente.get("/dashboard" + consulta)

    if renderizacoes:
        template, contexto = renderizacoes[-1]
    else:
        template, contexto = None, {}

    return resposta, template, contexto

with app.app_context():

    produtores = Usuario.query.filter_by(
        tipo="produtor"
    ).all()

    comprador = Usuario.query.filter_by(
        tipo="comprador"
    ).first()

    assert len(produtores) >= 2
    assert comprador is not None

    ids_produtores = [p.id for p in produtores]
    comprador_id = comprador.id

    esperados = {
        p.id: {
            "producao": calcular_indicadores_producao(p.id),
            "estoque": calcular_indicadores_estoque(p.id),
            "comercial": calcular_indicadores_comerciais(p.id)
        }
        for p in produtores
    }

print("\nTESTE 1 - Acesso sem autenticação")

resposta, template, contexto = consultar_dashboard()

assert resposta.status_code == 302
assert urlsplit(resposta.location).path == "/login"
assert template is None

print("✅ Acesso sem autenticação bloqueado!")

print("\nTESTE 2 - Isolamento entre produtores")

for produtor_id in ids_produtores:

    outro_id = next(
        p for p in ids_produtores
        if p != produtor_id
    )

    resposta, template, contexto = consultar_dashboard(
        produtor_id,
        f"?produtor_id={outro_id}"
    )

    assert resposta.status_code == 200
    assert template == "dashboard.html"

    assert contexto["erro_indicadores"] is False

    assert contexto["indicadores_producao"] == (
        esperados[produtor_id]["producao"]
    )

    assert contexto["indicadores_estoque"] == (
        esperados[produtor_id]["estoque"]
    )

    assert contexto["indicadores_comerciais"] == (
        esperados[produtor_id]["comercial"]
    )

    print(f"✅ Produtor {produtor_id}: acesso isolado!")

print("\nTESTE 3 - Dashboard do comprador")

resposta, template, contexto = consultar_dashboard(
    comprador_id
)

assert resposta.status_code == 200
assert template == "dashboard_comprador.html"

assert "indicadores_producao" not in contexto
assert "indicadores_estoque" not in contexto
assert "indicadores_comerciais" not in contexto

print("✅ Dashboard do comprador preservado!")

print("\nTESTE 4 - Indicadores inconsistentes")

with patch(
    "app.auth.routes.calcular_indicadores_estoque",
    side_effect=ValueError("Reserva inválida simulada.")
):

    resposta, template, contexto = consultar_dashboard(
        ids_produtores[0]
    )

assert resposta.status_code == 200
assert template == "dashboard.html"

assert contexto["erro_indicadores"] is True
assert contexto["indicadores_producao"] is None
assert contexto["indicadores_estoque"] is None
assert contexto["indicadores_comerciais"] is None

assert "Indicadores temporariamente indisponíveis." in (
    resposta.get_data(as_text=True)
)

print("✅ Indicadores inconsistentes bloqueados!")
print("✅ Aviso de indisponibilidade exibido!")

print("\nTESTE 5 - Interface com estoque")

produtor_com_estoque = next(
    pid for pid, dados in esperados.items()
    if dados["estoque"]["estoque_total_kg"] > 0
)

resposta, template, contexto = consultar_dashboard(
    produtor_com_estoque
)

html = resposta.get_data(as_text=True)

assert resposta.status_code == 200
assert 'class="prod-indicadores"' in html
assert 'class="prod-rosca"' in html
assert "Atividade comercial" in html

assert "Nenhum estoque cadastrado." not in html

print("✅ Indicadores exibidos!")
print("✅ Gráfico de estoque exibido!")
print("✅ Atividade comercial exibida!")

print("\nTESTE 6 - Interface sem estoque")

produtor_sem_estoque = next(
    pid for pid, dados in esperados.items()
    if dados["estoque"]["estoque_total_kg"] == 0
)

resposta, template, contexto = consultar_dashboard(
    produtor_sem_estoque
)

html = resposta.get_data(as_text=True)

assert resposta.status_code == 200
assert "Nenhum estoque cadastrado." in html
assert 'class="prod-rosca"' not in html

print("✅ Estoque vazio reconhecido!")
print("✅ Gráfico vazio ocultado corretamente!")

print("\nTESTE 7 - Interface protegida")

with patch(
    "app.auth.routes.calcular_indicadores_estoque",
    side_effect=ValueError("Inconsistência simulada.")
):

    resposta, template, contexto = consultar_dashboard(
        produtor_com_estoque
    )

html = resposta.get_data(as_text=True)

assert resposta.status_code == 200
assert "Resumo indisponível" in html

assert 'class="prod-indicadores"' not in html
assert 'class="prod-rosca"' not in html
assert "Atividade comercial" not in html

assert "Acesso rápido" in html

print("✅ Indicadores inconsistentes ocultados!")
print("✅ Aviso exibido!")
print("✅ Atalhos operacionais preservados!")

print("\n" + "=" * 60)
print("RESULTADO FINAL - DASHBOARD DO PRODUTOR")
print("=" * 60)
print("✅ Todos os 7 testes foram aprovados!")
print("✅ Autenticação e isolamento validados!")
print("✅ Interface normal validada!")
print("✅ Estoque vazio tratado corretamente!")
print("✅ Proteção visual validada!")
print("=" * 60)
