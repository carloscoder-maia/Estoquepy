import pytest
from fastapi.testclient import TestClient

from core.database import get_db
from core.dependencias import obter_servico_tokens
from core.tokens import TokenService
from main import app
from repositories.usuario import UsuarioRepository
from schemas.usuario import UsuarioCreate, UsuarioPermissaoUpdate
from services.usuario import UsuarioService


SENHA = "SenhaDeTeste123!"


@pytest.fixture
def client(db, monkeypatch):
    tokens = TokenService("estoquepy-chave-de-teste-para-o-fluxo-de-estoque")
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: db)
    monkeypatch.setitem(app.dependency_overrides, obter_servico_tokens, lambda: tokens)
    with TestClient(app) as cliente:
        yield cliente


def login(client, email):
    resposta = client.post("/auth/login", json={"email": email, "senha": SENHA})
    assert resposta.status_code == 200, resposta.text
    return {"Authorization": f"Bearer {resposta.json()['access_token']}"}


@pytest.fixture
def admin(client, db):
    usuario = UsuarioService().criar(
        db, UsuarioCreate(nome="Admin Fluxo", email="admin-fluxo@example.com", senha=SENHA)
    )
    UsuarioRepository().atualizar_permissao(
        db, usuario, UsuarioPermissaoUpdate(permissao="admin", ativo=True)
    )
    db.commit()
    return login(client, "admin-fluxo@example.com")


def cadastrar(client, url, dados, headers):
    resposta = client.post(url, json=dados, headers=headers)
    assert resposta.status_code == 201, resposta.text
    return resposta.json()


@pytest.fixture
def dados_produto(client, admin):
    categoria = cadastrar(client, "/categorias", {"nome": "Ferramentas"}, admin)
    fornecedor = cadastrar(
        client, "/fornecedores", {"nome": "Alfa", "cnpj": "12345678000195"}, admin
    )
    return {
        "nome": "Martelo",
        "sku": "MAR-FLUXO",
        "preco": "39.90",
        "estoque_minimo": 7,
        "categoria_id": categoria["id"],
        "fornecedor_id": fornecedor["id"],
    }


def test_fluxo_de_estoque(client, admin, dados_produto):
    operador = cadastrar(
        client, "/usuarios",
        {"nome": "Operador", "email": "operador-fluxo@example.com", "senha": SENHA},
        admin,
    )
    headers = login(client, operador["email"])
    assert client.post("/produtos", json=dados_produto, headers=headers).status_code == 403
    produto = cadastrar(client, "/produtos", dados_produto, admin)
    assert produto["quantidade"] == 0
    url = f"/produtos/{produto['id']}"

    entrada = cadastrar(
        client, "/movimentacoes",
        {"produto_id": produto["id"], "tipo": "entrada", "quantidade": 10}, headers,
    )
    assert entrada["usuario_id"] == operador["id"]
    saida = cadastrar(
        client, "/movimentacoes",
        {"produto_id": produto["id"], "tipo": "saida", "quantidade": 4}, headers,
    )
    assert saida["usuario_id"] == operador["id"]

    rejeitada = client.post(
        "/movimentacoes",
        json={"produto_id": produto["id"], "tipo": "saida", "quantidade": 7},
        headers=headers,
    )
    assert rejeitada.status_code == 409
    assert client.get(url, headers=headers).json()["quantidade"] == 6

    historico = client.get(
        "/movimentacoes", params={"produto_id": produto["id"]}, headers=headers
    )
    assert historico.status_code == 200
    assert [item["id"] for item in historico.json()] == [saida["id"], entrada["id"]]
    estoque_baixo = client.get("/produtos/estoque-baixo", headers=headers)
    assert estoque_baixo.status_code == 200
    assert produto["id"] in {item["id"] for item in estoque_baixo.json()}
    assert client.delete(url, headers=admin).status_code == 409


def test_atualizar_produto_e_tratar_conflitos(client, admin, dados_produto):
    produto = cadastrar(client, "/produtos", dados_produto, admin)
    url = f"/produtos/{produto['id']}"
    assert client.post("/produtos", json=dados_produto, headers=admin).status_code == 409

    invalido = {**dados_produto, "categoria_id": 2_147_483_647}
    assert client.put(url, json=invalido, headers=admin).status_code == 422

    atualizado = client.put(
        url, json={**dados_produto, "nome": "Martelo profissional"}, headers=admin
    )
    assert atualizado.status_code == 200
    busca = client.get("/produtos/sku/MAR-FLUXO", headers=admin)
    assert busca.json()["nome"] == "Martelo profissional"
    assert client.delete(url, headers=admin).status_code == 204
    assert client.get(url, headers=admin).status_code == 404


def test_admin_pode_editar_e_desativar_operador(client, admin):
    usuario = cadastrar(
        client, "/usuarios",
        {"nome": "Operador", "email": "editar-fluxo@example.com", "senha": SENHA},
        admin,
    )
    url = f"/usuarios/{usuario['id']}"
    headers = login(client, usuario["email"])
    resposta = client.put(
        url, json={"nome": "Nome atualizado", "email": usuario["email"]}, headers=admin
    )
    assert resposta.status_code == 200
    assert client.get(url, headers=admin).json()["nome"] == "Nome atualizado"
    assert client.delete(url, headers=admin).status_code == 204
    assert client.get(url, headers=admin).json()["ativo"] is False
    assert client.get("/auth/me", headers=headers).status_code == 401


def test_historico_valida_periodo_e_autenticacao(client, admin):
    assert client.get("/movimentacoes").status_code == 401
    resposta = client.get(
        "/movimentacoes", params={"inicio": "2026-01-01T00:00:00Z"}, headers=admin
    )
    assert resposta.status_code == 422
    assert client.get("/movimentacoes/-1", headers=admin).status_code == 404
