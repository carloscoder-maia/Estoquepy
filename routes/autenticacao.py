from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from core.database import get_db
from core.dependencias import obter_servico_tokens, obter_usuario_atual
from core.tokens import TokenService
from models.usuario import Usuario
from schemas.usuario import UsuarioLogin, UsuarioResponse
from services.autenticacao import AutenticacaoService, CredenciaisInvalidasError


router = APIRouter(prefix="/auth", tags=["Autenticação"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


@router.post("/login", response_model=TokenResponse)
def login(
    dados: UsuarioLogin,
    db: Annotated[Session, Depends(get_db)],
    tokens: Annotated[TokenService, Depends(obter_servico_tokens)],
) -> TokenResponse:
    try:
        usuario = AutenticacaoService().autenticar(db, dados)
    except CredenciaisInvalidasError as erro:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(erro),
            headers={"WWW-Authenticate": "Bearer"},
        ) from erro

    return TokenResponse(access_token=tokens.criar_token(usuario.id))


@router.get("/me", response_model=UsuarioResponse)
def consultar_perfil(
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
) -> Usuario:
    return usuario