from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.database import get_db
from core.dependencias import exigir_admin, obter_usuario_atual
from models.categoria import Categoria
from schemas.categoria import CategoriaCreate, CategoriaResponse, CategoriaUpdate
from services.categoria import (
    CategoriaDuplicadaError,
    CategoriaNaoEncontradaError,
    CategoriaService,
)


router = APIRouter(prefix="/categorias", tags=["Categorias"])
service = CategoriaService()
Sessao = Annotated[Session, Depends(get_db)]


@contextmanager
def gravar_categoria(db: Session) -> Iterator[None]:
    try:
        yield
        db.commit()
    except CategoriaNaoEncontradaError as erro:
        db.rollback()
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    except CategoriaDuplicadaError as erro:
        db.rollback()
        raise HTTPException(status_code=409, detail=str(erro)) from erro
    except IntegrityError as erro:
        db.rollback()
        diagnostico = getattr(erro.orig, "diag", None)
        restricao = getattr(diagnostico, "constraint_name", None)

        if restricao == "categorias_nome_key":
            raise HTTPException(
                status_code=409,
                detail="Já existe uma categoria com esse nome.",
            ) from erro

        if restricao == "produtos_categoria_id_fkey":
            raise HTTPException(
                status_code=409,
                detail="A categoria possui produtos vinculados.",
            ) from erro

        raise
    except Exception:
        db.rollback()
        raise


@router.get(
    "",
    response_model=list[CategoriaResponse],
    dependencies=[Depends(obter_usuario_atual)],
)
def listar_categorias(db: Sessao) -> list[Categoria]:
    return service.listar(db)


@router.get(
    "/{categoria_id}",
    response_model=CategoriaResponse,
    dependencies=[Depends(obter_usuario_atual)],
)
def buscar_categoria(categoria_id: int, db: Sessao) -> Categoria:
    try:
        return service.buscar_por_id(db, categoria_id)
    except CategoriaNaoEncontradaError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro


@router.post(
    "",
    response_model=CategoriaResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(exigir_admin)],
)
def criar_categoria(dados: CategoriaCreate, db: Sessao) -> CategoriaResponse:
    with gravar_categoria(db):
        categoria = service.criar(db, dados)
        resposta = CategoriaResponse.model_validate(categoria)

    return resposta


@router.put(
    "/{categoria_id}",
    response_model=CategoriaResponse,
    dependencies=[Depends(exigir_admin)],
)
def atualizar_categoria(
    categoria_id: int, dados: CategoriaUpdate, db: Sessao
) -> CategoriaResponse:
    with gravar_categoria(db):
        categoria = service.atualizar(db, categoria_id, dados)
        resposta = CategoriaResponse.model_validate(categoria)

    return resposta


@router.delete(
    "/{categoria_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(exigir_admin)],
)
def excluir_categoria(categoria_id: int, db: Sessao) -> Response:
    with gravar_categoria(db):
        service.excluir(db, categoria_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)