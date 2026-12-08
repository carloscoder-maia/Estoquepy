import pytest
from fastapi.testclient import TestClient

from core.database import get_db
from core.dependencias import obter_servico_tokens
from core.tokens import TokenService
from main import app
from repositories.usuario import UsuarioRepository
from schemas.usuario import UsuarioCreate, UsuarioPermissaoUpdate
from services.usuario import UsuarioService


SENHA_DE_TESTE = "SenhaDeTeste123!"
CHAVE_DE_TESTE = "estoquepy-chave-ficticia-para-testes-da-api"


@pytest.fixture
def client(db, monkeypatch):
    tokens = TokenService(CHAVE_DE_TESTE)

    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: db)
    monkeypatch.setitem(
        app.dependency_overrides,
        obter_servico_tokens,
        lambda: tokens,
    )

    with TestClient(app) as cliente:
        yield cliente


@pytest.fixture
def operador(db):
    return UsuarioService().criar(
        db,
        UsuarioCreate(
            nome="Operador Teste",
            email="operador@example.com",
            senha=SENHA_DE_TESTE,
        ),
    )


@pytest.fixture
def admin(db):
    usuario = UsuarioService().criar(
        db,
        UsuarioCreate(
            nome="Admin Teste",
            email="admin@example.com",
            senha=SENHA_DE_TESTE,
        ),
    )

    return UsuarioRepository().atualizar_permissao(
        db,
        usuario,
        UsuarioPermissaoUpdate(permissao="admin", ativo=True),
    )


def autenticar(client, email):
    resposta = client.post(
        "/auth/login",
        json={"email": email, "senha": SENHA_DE_TESTE},
    )

    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["token_type"] == "bearer"

    return {"Authorization": f"Bearer {dados['access_token']}"}


def test_exigir_token_para_consultar_perfil(client):
    resposta = client.get("/auth/me")

    assert resposta.status_code == 401
    assert resposta.headers["www-authenticate"] == "Bearer"


def test_rejeitar_token_invalido(client):
    resposta = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer token-invalido"},
    )

    assert resposta.status_code == 401


def test_rejeitar_login_com_senha_incorreta(client, operador):
    resposta = client.post(
        "/auth/login",
        json={"email": operador.email, "senha": "SenhaIncorreta123!"},
    )

    assert resposta.status_code == 401
    assert resposta.json() == {"detail": "E-mail ou senha inválidos."}


def test_operador_acessa_perfil_mas_nao_lista_usuarios(client, operador):
    headers = autenticar(client, operador.email)

    perfil = client.get("/auth/me", headers=headers)
    listagem = client.get("/usuarios", headers=headers)

    assert perfil.status_code == 200
    assert perfil.json()["id"] == operador.id
    assert perfil.json()["permissao"] == "operador"
    assert "senha_hash" not in perfil.json()
    assert listagem.status_code == 403


def test_admin_pode_listar_usuarios(client, admin, operador):
    headers = autenticar(client, admin.email)

    resposta = client.get("/usuarios", headers=headers)

    assert resposta.status_code == 200
    usuarios = resposta.json()
    assert {admin.id, operador.id} <= {usuario["id"] for usuario in usuarios}
    assert all("senha_hash" not in usuario for usuario in usuarios)


def test_rejeitar_token_emitido_antes_da_desativacao(client, db, operador):
    headers = autenticar(client, operador.email)
    UsuarioService().desativar(db, operador.id)

    resposta = client.get("/auth/me", headers=headers)

    assert resposta.status_code == 401