import pytest

from schemas.usuario import UsuarioCreate, UsuarioLogin
from services.autenticacao import (
    AutenticacaoService,
    CredenciaisInvalidasError,
)
from services.usuario import UsuarioService


@pytest.fixture
def usuario(db):
    return UsuarioService().criar(
        db,
        UsuarioCreate(
            nome="Operador Teste",
            email="operador@example.com",
            senha="SenhaDeTeste123!",
        ),
    )


def test_autenticar_com_credenciais_validas(db, usuario):
    dados = UsuarioLogin(
        email=usuario.email,
        senha="SenhaDeTeste123!",
    )

    autenticado = AutenticacaoService().autenticar(db, dados)

    assert autenticado.id == usuario.id
    assert autenticado.ativo is True


@pytest.mark.parametrize(
    ("email", "senha"),
    [
        ("operador@example.com", "SenhaIncorreta123!"),
        ("inexistente@example.com", "SenhaDeTeste123!"),
    ],
    ids=["senha-incorreta", "email-inexistente"],
)
def test_rejeitar_credenciais_invalidas(db, usuario, email, senha):
    dados = UsuarioLogin(email=email, senha=senha)

    with pytest.raises(
        CredenciaisInvalidasError, match=r"^E-mail ou senha inválidos\.$"
    ):
        AutenticacaoService().autenticar(db, dados)


def test_rejeitar_login_de_usuario_inativo(db, usuario):
    UsuarioService().desativar(db, usuario.id)
    dados = UsuarioLogin(
        email=usuario.email,
        senha="SenhaDeTeste123!",
    )

    with pytest.raises(
        CredenciaisInvalidasError, match=r"^E-mail ou senha inválidos\.$"
    ):
        AutenticacaoService().autenticar(db, dados)