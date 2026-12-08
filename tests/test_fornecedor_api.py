from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from core.database import get_db
from core.dependencias import obter_servico_tokens
from core.tokens import TokenService
from main import app
from repositories.categoria import CategoriaRepository
from repositories.produto import ProdutoRepository
from repositories.usuario import UsuarioRepository
from schemas.categoria import CategoriaCreate
from schemas.produto import ProdutoCreate
from schemas.usuario import UsuarioCreate, UsuarioPermissaoUpdate
from services.usuario import UsuarioService


@pytest.fixture
def tokens():
    return TokenService("estoquepy-chave-ficticia-para-testes-de-fornecedores")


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
            email="admin.fornecedores@example.com",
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
            email="operador.fornecedores@example.com",
            senha="SenhaDeTeste123!",
        ),
    )

    ids = {"admin": admin.id, "operador": operador.id}
    db.commit()

    return {
        permissao: {"Authorization": f"Bearer {tokens.criar_token(usuario_id)}"}
        for permissao, usuario_id in ids.items()
    }


def cadastrar_fornecedor(
    client,
    headers,
    nome="Distribuidora Alfa",
    cnpj="12.345.678/0001-95",
):
    resposta = client.post(
        "/fornecedores",
        json={"nome": nome, "cnpj": cnpj},
        headers=headers,
    )

    assert resposta.status_code == 201, resposta.text
    return resposta.json()


def test_admin_pode_cadastrar_consultar_atualizar_e_excluir(
    client, headers_por_permissao
):
    headers = headers_por_permissao["admin"]
    fornecedor = cadastrar_fornecedor(client, headers)
    url = f"/fornecedores/{fornecedor['id']}"

    assert fornecedor["cnpj"] == "12345678000195"

    consulta = client.get(url, headers=headers)
    assert consulta.status_code == 200
    assert consulta.json()["nome"] == "Distribuidora Alfa"

    atualizacao = client.put(
        url,
        json={
            "nome": "Distribuidora Alfa Ltda",
            "cnpj": "12.345.678/0001-95",
            "email": "contato@example.com",
        },
        headers=headers,
    )

    assert atualizacao.status_code == 200
    assert atualizacao.json()["id"] == fornecedor["id"]
    assert atualizacao.json()["cnpj"] == "12345678000195"

    perfil_atualizado = client.get(url, headers=headers)
    assert perfil_atualizado.json()["nome"] == "Distribuidora Alfa Ltda"
    assert perfil_atualizado.json()["email"] == "contato@example.com"

    exclusao = client.delete(url, headers=headers)
    assert exclusao.status_code == 204
    assert exclusao.content == b""
    assert client.get(url, headers=headers).status_code == 404


def test_operador_pode_consultar_e_filtrar_mas_nao_pode_alterar(
    client, headers_por_permissao
):
    admin = headers_por_permissao["admin"]
    operador = headers_por_permissao["operador"]
    alfa = cadastrar_fornecedor(client, admin)
    beta = cadastrar_fornecedor(
        client, admin, nome="Ferragens Beta", cnpj="11.222.333/0001-81"
    )
    url = f"/fornecedores/{alfa['id']}"

    listagem = client.get("/fornecedores", headers=operador)
    assert listagem.status_code == 200
    assert {alfa["id"], beta["id"]} <= {
        fornecedor["id"] for fornecedor in listagem.json()
    }

    filtrados = client.get(
        "/fornecedores", params={"nome": "ALFA"}, headers=operador
    )
    assert filtrados.status_code == 200
    ids_filtrados = {fornecedor["id"] for fornecedor in filtrados.json()}
    assert alfa["id"] in ids_filtrados
    assert beta["id"] not in ids_filtrados
    assert client.get(url, headers=operador).status_code == 200

    cadastro = client.post(
        "/fornecedores",
        json={"nome": "Outro Fornecedor", "cnpj": "22333444000155"},
        headers=operador,
    )
    atualizacao = client.put(
        url,
        json={"nome": "Nome alterado", "cnpj": alfa["cnpj"]},
        headers=operador,
    )
    exclusao = client.delete(url, headers=operador)

    assert cadastro.status_code == 403
    assert atualizacao.status_code == 403
    assert exclusao.status_code == 403
    assert client.get(url, headers=operador).json()["nome"] == "Distribuidora Alfa"


def test_listagem_exige_token(client):
    resposta = client.get("/fornecedores")

    assert resposta.status_code == 401
    assert resposta.headers["www-authenticate"] == "Bearer"


def test_buscar_fornecedor_inexistente(client, headers_por_permissao):
    resposta = client.get(
        "/fornecedores/-1",
        headers=headers_por_permissao["operador"],
    )

    assert resposta.status_code == 404


def test_rejeitar_cnpj_duplicado(client, headers_por_permissao):
    headers = headers_por_permissao["admin"]
    cadastrar_fornecedor(client, headers)

    resposta = client.post(
        "/fornecedores",
        json={"nome": "Fornecedor Duplicado", "cnpj": "12345678000195"},
        headers=headers,
    )

    assert resposta.status_code == 409
    assert resposta.json()["detail"] == "Já existe um fornecedor com esse CNPJ."


def test_rejeitar_exclusao_de_fornecedor_com_produto(
    client, db, headers_por_permissao
):
    headers = headers_por_permissao["admin"]
    fornecedor = cadastrar_fornecedor(client, headers)
    categoria = CategoriaRepository().criar(
        db,
        CategoriaCreate(nome="Ferramentas"),
    )

    ProdutoRepository().criar(
        db,
        ProdutoCreate(
            nome="Martelo",
            sku="MAR-FORN-001",
            preco=Decimal("39.90"),
            categoria_id=categoria.id,
            fornecedor_id=fornecedor["id"],
        ),
    )
    db.commit()

    url = f"/fornecedores/{fornecedor['id']}"
    resposta = client.delete(url, headers=headers)

    assert resposta.status_code == 409
    assert resposta.json()["detail"] == "O fornecedor possui produtos vinculados."
    assert client.get(url, headers=headers).status_code == 200