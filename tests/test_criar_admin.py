from contextlib import contextmanager

import pytest

from core import criar_admin
from schemas.usuario import UsuarioCreate
from services.autenticacao import AutenticacaoService
from schemas.usuario import UsuarioLogin


def test_criar_primeiro_admin_e_impedir_segundo(db, monkeypatch):
    @contextmanager
    def transacao_de_teste():
        with db.begin_nested():
            yield db

    monkeypatch.setattr(criar_admin.SessionLocal, "begin", transacao_de_teste)
    dados = UsuarioCreate(
        nome="Primeiro Admin",
        email="primeiro-admin@example.com",
        senha="SenhaDeTeste123!",
    )

    criar_admin.criar_primeiro_admin(dados)
    admin = AutenticacaoService().autenticar(
        db, UsuarioLogin(email=dados.email, senha=dados.senha)
    )

    assert admin.permissao == "admin"
    assert admin.ativo is True

    outro = UsuarioCreate(
        nome="Outro Admin",
        email="outro-admin@example.com",
        senha="SenhaDeTeste123!",
    )
    with pytest.raises(ValueError, match="já tem um administrador ativo"):
        criar_admin.criar_primeiro_admin(outro)
