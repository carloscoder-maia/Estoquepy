from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.database import get_db
from core.dependencias import exigir_admin, obter_usuario_atual
from models.fornecedor import Fornecedor
from schemas.fornecedor import FornecedorCreate, FornecedorResponse, FornecedorUpdate
from services.fornecedor import (
    FornecedorDuplicadoError,
    FornecedorNaoEncontradoError,
    FornecedorService,
)


router = APIRouter(prefix="/fornecedores", tags=["Fornecedores"])
service = FornecedorService()
Sessao = Annotated[Session, Depends(get_db)]


@contextmanager
def gravar_fornecedor(db: Session) -> Iterator[None]:
    try:
        yield
        db.commit()
    except FornecedorNaoEncontradoError as erro:
        db.rollback()
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    except FornecedorDuplicadoError as erro:
        db.rollback()
        raise HTTPException(status_code=409, detail=str(erro)) from erro
    except IntegrityError as erro:
        db.rollback()
        diagnostico = getattr(erro.orig, "diag", None)
        restricao = getattr(diagnostico, "constraint_name", None)

        if restricao == "produtos_fornecedor_id_fkey":
            raise HTTPException(
                status_code=409,
                detail="O fornecedor possui produtos vinculados.",
            ) from erro

        raise
    except Exception:
        db.rollback()
        raise


@router.get(
    "",
    response_model=list[FornecedorResponse],
    dependencies=[Depends(obter_usuario_atual)],
)
def listar_fornecedores(
    db: Sessao,
    nome: Annotated[str | None, Query(min_length=1, max_length=150)] = None,
) -> list[Fornecedor]:
    if nome is not None:
        return service.buscar_por_nome(db, nome)

    return service.listar(db)


@router.get(
    "/{fornecedor_id}",
    response_model=FornecedorResponse,
    dependencies=[Depends(obter_usuario_atual)],
)
def buscar_fornecedor(fornecedor_id: int, db: Sessao) -> Fornecedor:
    try:
        return service.buscar_por_id(db, fornecedor_id)
    except FornecedorNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro


@router.post(
    "",
    response_model=FornecedorResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(exigir_admin)],
)
def criar_fornecedor(dados: FornecedorCreate, db: Sessao) -> FornecedorResponse:
    with gravar_fornecedor(db):
        fornecedor = service.criar(db, dados)
        resposta = FornecedorResponse.model_validate(fornecedor)

    return resposta


@router.put(
    "/{fornecedor_id}",
    response_model=FornecedorResponse,
    dependencies=[Depends(exigir_admin)],
)
def atualizar_fornecedor(
    fornecedor_id: int, dados: FornecedorUpdate, db: Sessao
) -> FornecedorResponse:
    with gravar_fornecedor(db):
        fornecedor = service.atualizar(db, fornecedor_id, dados)
        resposta = FornecedorResponse.model_validate(fornecedor)

    return resposta


@router.delete(
    "/{fornecedor_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(exigir_admin)],
)
def excluir_fornecedor(fornecedor_id: int, db: Sessao) -> Response:
    with gravar_fornecedor(db):
        service.excluir(db, fornecedor_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)