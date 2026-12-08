from datetime import datetime, timedelta, timezone

import jwt
import pytest

from core.tokens import TokenInvalidoError, TokenService


CHAVE_DE_TESTE = "estoquepy-chave-ficticia-apenas-para-testes"


@pytest.fixture
def service():
    return TokenService(CHAVE_DE_TESTE)


def test_token_valido_retorna_id_do_usuario(service):
    token = service.criar_token(usuario_id=42)

    assert service.obter_usuario_id(token) == 42


def test_rejeitar_token_expirado(service):
    agora = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": "42",
            "iat": agora - timedelta(minutes=31),
            "exp": agora - timedelta(minutes=1),
        },
        CHAVE_DE_TESTE,
        algorithm=TokenService.ALGORITMO,
    )

    with pytest.raises(TokenInvalidoError, match="Token inválido ou expirado"):
        service.obter_usuario_id(token)


def test_rejeitar_token_assinado_com_outra_chave(service):
    outro_service = TokenService(
        "estoquepy-outra-chave-ficticia-apenas-para-testes"
    )
    token = outro_service.criar_token(usuario_id=42)

    with pytest.raises(TokenInvalidoError, match="Token inválido ou expirado"):
        service.obter_usuario_id(token)


def test_rejeitar_token_sem_expiracao(service):
    token = jwt.encode(
        {"sub": "42", "iat": datetime.now(timezone.utc)},
        CHAVE_DE_TESTE,
        algorithm=TokenService.ALGORITMO,
    )

    with pytest.raises(TokenInvalidoError, match="Token inválido ou expirado"):
        service.obter_usuario_id(token)