from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from core.database import get_db
from core.dependencias import exigir_admin
from models.usuario import Usuario
from routes.gravacao import gravar
from schemas.usuario import UsuarioCreate, UsuarioResponse, UsuarioUpdate
from services.usuario import (
    UsuarioDuplicadoError,
    UsuarioNaoEncontradoError,
    UsuarioService,
)


router = APIRouter(
    prefix="/usuarios", tags=["Usuários"], dependencies=[Depends(exigir_admin)]
)
Sessao = Annotated[Session, Depends(get_db)]
service = UsuarioService()


@router.get("", response_model=list[UsuarioResponse])
def listar_usuarios(db: Sessao) -> list[Usuario]:
    return service.listar(db)


@router.get("/{usuario_id}", response_model=UsuarioResponse)
def buscar_usuario(usuario_id: int, db: Sessao) -> Usuario:
    try:
        return service.buscar_por_id(db, usuario_id)
    except UsuarioNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro


@router.post("", response_model=UsuarioResponse, status_code=201)
def criar_usuario(dados: UsuarioCreate, db: Sessao) -> UsuarioResponse:
    try:
        with gravar(db):
            return UsuarioResponse.model_validate(service.criar(db, dados))
    except UsuarioDuplicadoError as erro:
        raise HTTPException(status_code=409, detail=str(erro)) from erro


@router.put("/{usuario_id}", response_model=UsuarioResponse)
def atualizar_usuario(
    usuario_id: int,
    dados: UsuarioUpdate,
    db: Sessao,
    admin: Annotated[Usuario, Depends(exigir_admin)],
) -> UsuarioResponse:
    try:
        with gravar(db):
            usuario = service.buscar_por_id(db, usuario_id)
            if usuario.permissao == "admin" and usuario.id != admin.id:
                raise HTTPException(status_code=403, detail="Apenas o titular pode editar este administrador.")
            return UsuarioResponse.model_validate(service.atualizar(db, usuario_id, dados))
    except UsuarioNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    except UsuarioDuplicadoError as erro:
        raise HTTPException(status_code=409, detail=str(erro)) from erro


@router.delete("/{usuario_id}", status_code=204)
def desativar_usuario(usuario_id: int, db: Sessao) -> Response:
    try:
        with gravar(db):
            usuario = service.buscar_por_id(db, usuario_id)
            if usuario.permissao == "admin":
                raise HTTPException(status_code=409, detail="A rota desativa somente operadores.")
            service.desativar(db, usuario_id)
    except UsuarioNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    return Response(status_code=204)
