from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session

from core.database import get_db
from core.dependencias import exigir_admin, obter_usuario_atual
from models.produto import Produto
from routes.gravacao import gravar
from schemas.produto import ProdutoCreate, ProdutoResponse, ProdutoUpdate
from services.produto import (
    ProdutoDuplicadoError,
    ProdutoNaoEncontradoError,
    ProdutoService,
    VinculoProdutoInvalidoError,
)


router = APIRouter(prefix="/produtos", tags=["Produtos"])
service = ProdutoService()
Sessao = Annotated[Session, Depends(get_db)]
leitura = [Depends(obter_usuario_atual)]
escrita = [Depends(exigir_admin)]


@router.get("", response_model=list[ProdutoResponse], dependencies=leitura)
def listar_produtos(
    db: Sessao,
    nome: Annotated[str | None, Query(min_length=1, max_length=150)] = None,
    categoria_id: Annotated[int | None, Query(gt=0)] = None,
    fornecedor_id: Annotated[int | None, Query(gt=0)] = None,
) -> list[Produto]:
    filtros = sum(valor is not None for valor in (nome, categoria_id, fornecedor_id))
    if filtros > 1:
        raise HTTPException(status_code=422, detail="Informe apenas um filtro.")
    if nome is not None:
        return service.buscar_por_nome(db, nome)
    if categoria_id is not None:
        return service.buscar_por_categoria(db, categoria_id)
    if fornecedor_id is not None:
        return service.buscar_por_fornecedor(db, fornecedor_id)
    return service.listar(db)


@router.get("/estoque-baixo", response_model=list[ProdutoResponse], dependencies=leitura)
def listar_estoque_baixo(db: Sessao) -> list[Produto]:
    return service.listar_estoque_baixo(db)


@router.get("/sku/{sku}", response_model=ProdutoResponse, dependencies=leitura)
def buscar_produto_por_sku(sku: str, db: Sessao) -> Produto:
    try:
        return service.buscar_por_sku(db, sku)
    except ProdutoNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro


@router.get("/{produto_id}", response_model=ProdutoResponse, dependencies=leitura)
def buscar_produto(produto_id: int, db: Sessao) -> Produto:
    try:
        return service.buscar_por_id(db, produto_id)
    except ProdutoNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro


@router.post("", response_model=ProdutoResponse, status_code=201, dependencies=escrita)
def criar_produto(dados: ProdutoCreate, db: Sessao) -> ProdutoResponse:
    try:
        with gravar(db):
            return ProdutoResponse.model_validate(service.criar(db, dados))
    except ProdutoDuplicadoError as erro:
        raise HTTPException(status_code=409, detail=str(erro)) from erro
    except VinculoProdutoInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro)) from erro


@router.put("/{produto_id}", response_model=ProdutoResponse, dependencies=escrita)
def atualizar_produto(
    produto_id: int, dados: ProdutoUpdate, db: Sessao
) -> ProdutoResponse:
    try:
        with gravar(db):
            return ProdutoResponse.model_validate(service.atualizar(db, produto_id, dados))
    except ProdutoNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    except ProdutoDuplicadoError as erro:
        raise HTTPException(status_code=409, detail=str(erro)) from erro
    except VinculoProdutoInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro)) from erro


@router.delete("/{produto_id}", status_code=204, dependencies=escrita)
def excluir_produto(produto_id: int, db: Sessao) -> Response:
    try:
        with gravar(
            db, conflitos={"movimentacoes_produto_id_fkey": "O produto possui movimentações."}
        ):
            service.excluir(db, produto_id)
    except ProdutoNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    return Response(status_code=204)
