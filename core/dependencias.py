from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from core.database import get_db
from core.tokens import TokenInvalidoError, TokenService
from models.usuario import Usuario
from repositories.usuario import UsuarioRepository


bearer = HTTPBearer(auto_error=False, bearerFormat="JWT")


def obter_servico_tokens() -> TokenService:
    return TokenService.da_configuracao()


def obter_usuario_atual(
    db: Annotated[Session, Depends(get_db)],
    credenciais: Annotated[
        HTTPAuthorizationCredentials | None, Depends(bearer)
    ],
    tokens: Annotated[TokenService, Depends(obter_servico_tokens)],
) -> Usuario:
    erro = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token ausente, inválido ou expirado.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credenciais is None:
        raise erro

    try:
        usuario_id = tokens.obter_usuario_id(credenciais.credentials)
    except TokenInvalidoError as exc:
        raise erro from exc

    usuario = UsuarioRepository().buscar_por_id(db, usuario_id)

    if usuario is None or not usuario.ativo:
        raise erro

    return usuario


def exigir_admin(
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
) -> Usuario:
    if usuario.permissao != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso restrito a administradores.",
        )

    return usuario