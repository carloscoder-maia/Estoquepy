from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from core.database import get_db
from core.dependencias import obter_servico_tokens
from core.tokens import TokenService
from main import app
from repositories.fornecedor import FornecedorRepository
from repositories.produto import ProdutoRepository
from repositories.usuario import UsuarioRepository
from schemas.fornecedor import FornecedorCreate
from schemas.produto import ProdutoCreate
from schemas.usuario import UsuarioCreate, UsuarioPermissaoUpdate
from services.usuario import UsuarioService


@pytest.fixture
def tokens():
    return TokenService("estoquepy-chave-ficticia-para-testes-de-categorias")


@pytest.fixture
def client(db, tokens, monkeypatch):
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: db)
    monkeypatch.setitem(
        app.dependency_overrides,
        obter_servico_tokens,
        lambda: tokens,
    )

    with TestClient(app) as cliente:
        yield cliente


@pytest.fixture
def headers_por_permissao(db, tokens):
    service = UsuarioService()
    admin = service.criar(
        db,
        UsuarioCreate(
            nome="Admin Teste",
            email="admin.categorias@example.com",
            senha="SenhaDeTeste123!",
        ),
    )
    UsuarioRepository().atualizar_permissao(
        db,
        admin,
        UsuarioPermissaoUpdate(permissao="admin", ativo=True),
    )
    operador = service.criar(
        db,
        UsuarioCreate(
            nome="Operador Teste",
            email="operador.categorias@example.com",
            senha="SenhaDeTeste123!",
        ),
    )
    ids = {"admin": admin.id, "operador": operador.id}
    db.commit()

    return {
        permissao: {"Authorization": f"Bearer {tokens.criar_token(usuario_id)}"}
        for permissao, usuario_id in ids.items()
    }


def cadastrar_categoria(client, headers, nome="Ferramentas"):
    resposta = client.post(
        "/categorias",
        json={"nome": nome},
        headers=headers,
    )

    assert resposta.status_code == 201, resposta.text
    return resposta.json()


def test_admin_pode_cadastrar_consultar_atualizar_e_excluir(
    client, headers_por_permissao
):
    headers = headers_por_permissao["admin"]
    categoria = cadastrar_categoria(client, headers)
    url = f"/categorias/{categoria['id']}"

    consulta = client.get(url, headers=headers)
    assert consulta.status_code == 200
    assert consulta.json()["nome"] == "Ferramentas"

    atualizacao = client.put(
        url,
        json={"nome": "Ferramentas manuais", "descricao": "Uso geral"},
        headers=headers,
    )
    assert atualizacao.status_code == 200
    assert atualizacao.json()["id"] == categoria["id"]
    assert atualizacao.json()["descricao"] == "Uso geral"
    assert client.get(url, headers=headers).json()["nome"] == "Ferramentas manuais"

    exclusao = client.delete(url, headers=headers)
    assert exclusao.status_code == 204
    assert exclusao.content == b""
    assert client.get(url, headers=headers).status_code == 404


def test_operador_pode_consultar_mas_nao_pode_alterar(
    client, headers_por_permissao
):
    categoria = cadastrar_categoria(client, headers_por_permissao["admin"])
    headers = headers_por_permissao["operador"]
    url = f"/categorias/{categoria['id']}"

    listagem = client.get("/categorias", headers=headers)
    assert listagem.status_code == 200
    assert categoria["id"] in {item["id"] for item in listagem.json()}
    assert client.get(url, headers=headers).status_code == 200

    cadastro = client.post(
        "/categorias", json={"nome": "Outra categoria"}, headers=headers
    )
    atualizacao = client.put(
        url, json={"nome": "Nome alterado"}, headers=headers
    )
    exclusao = client.delete(url, headers=headers)

    assert cadastro.status_code == 403
    assert atualizacao.status_code == 403
    assert exclusao.status_code == 403
    assert client.get(url, headers=headers).json()["nome"] == "Ferramentas"


def test_listagem_exige_token(client):
    resposta = client.get("/categorias")

    assert resposta.status_code == 401
    assert resposta.headers["www-authenticate"] == "Bearer"


def test_buscar_categoria_inexistente(client, headers_por_permissao):
    resposta = client.get(
        "/categorias/-1",
        headers=headers_por_permissao["operador"],
    )

    assert resposta.status_code == 404


def test_rejeitar_nome_de_categoria_duplicado(client, headers_por_permissao):
    headers = headers_por_permissao["admin"]
    cadastrar_categoria(client, headers)

    resposta = client.post(
        "/categorias",
        json={"nome": "Ferramentas"},
        headers=headers,
    )

    assert resposta.status_code == 409
    assert resposta.json()["detail"] == "Já existe uma categoria com esse nome."


def test_rejeitar_exclusao_de_categoria_com_produto(
    client, db, headers_por_permissao
):
    headers = headers_por_permissao["admin"]
    categoria = cadastrar_categoria(client, headers)

    fornecedor = FornecedorRepository().criar(
        db,
        FornecedorCreate(
            nome="Distribuidora Alfa",
            cnpj="12345678000195",
        ),
    )
    ProdutoRepository().criar(
        db,
        ProdutoCreate(
            nome="Martelo",
            sku="MAR-CAT-001",
            preco=Decimal("39.90"),
            categoria_id=categoria["id"],
            fornecedor_id=fornecedor.id,
        ),
    )
    db.commit()

    url = f"/categorias/{categoria['id']}"
    resposta = client.delete(url, headers=headers)

    assert resposta.status_code == 409
    assert resposta.json()["detail"] == "A categoria possui produtos vinculados."
    assert client.get(url, headers=headers).status_code == 200