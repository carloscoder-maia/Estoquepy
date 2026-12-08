from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import AwareDatetime
from sqlalchemy.orm import Session

from core.database import get_db
from core.dependencias import obter_usuario_atual
from models.movimentacao import Movimentacao
from models.usuario import Usuario
from routes.gravacao import gravar
from schemas.movimentacao import MovimentacaoCreate, MovimentacaoResponse
from services.movimentacao import (
    EstoqueInsuficienteError,
    MovimentacaoNaoEncontradaError,
    MovimentacaoService,
    UsuarioInativoError,
)
from services.produto import ProdutoNaoEncontradoError
from services.usuario import UsuarioNaoEncontradoError


router = APIRouter(prefix="/movimentacoes", tags=["Movimentações"])
service = MovimentacaoService()
Sessao = Annotated[Session, Depends(get_db)]
leitura = [Depends(obter_usuario_atual)]


@router.get("", response_model=list[MovimentacaoResponse], dependencies=leitura)
def listar_movimentacoes(
    db: Sessao,
    produto_id: Annotated[int | None, Query(gt=0)] = None,
    usuario_id: Annotated[int | None, Query(gt=0)] = None,
    tipo: Literal["entrada", "saida"] | None = None,
    inicio: AwareDatetime | None = None,
    fim: AwareDatetime | None = None,
) -> list[Movimentacao]:
    periodo = inicio is not None or fim is not None
    filtros = sum((produto_id is not None, usuario_id is not None, tipo is not None, periodo))
    if filtros > 1:
        raise HTTPException(status_code=422, detail="Informe apenas um filtro.")
    if produto_id is not None:
        return service.buscar_por_produto(db, produto_id)
    if usuario_id is not None:
        return service.buscar_por_usuario(db, usuario_id)
    if tipo is not None:
        return service.buscar_por_tipo(db, tipo)
    if periodo:
        if inicio is None or fim is None or inicio >= fim:
            raise HTTPException(status_code=422, detail="Informe início e fim em ordem crescente.")
        return service.buscar_por_periodo(db, inicio, fim)
    return service.listar(db)


@router.get("/{movimentacao_id}", response_model=MovimentacaoResponse, dependencies=leitura)
def buscar_movimentacao(movimentacao_id: int, db: Sessao) -> Movimentacao:
    try:
        return service.buscar_por_id(db, movimentacao_id)
    except MovimentacaoNaoEncontradaError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro


@router.post("", response_model=MovimentacaoResponse, status_code=201)
def registrar_movimentacao(
    dados: MovimentacaoCreate,
    db: Sessao,
    usuario: Annotated[Usuario, Depends(obter_usuario_atual)],
) -> MovimentacaoResponse:
    try:
        with gravar(db):
            movimentacao = service.registrar(db, dados, usuario.id)
            return MovimentacaoResponse.model_validate(movimentacao)
    except ProdutoNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    except EstoqueInsuficienteError as erro:
        raise HTTPException(status_code=409, detail=str(erro)) from erro
    except (UsuarioInativoError, UsuarioNaoEncontradoError) as erro:
        raise HTTPException(status_code=401, detail=str(erro), headers={"WWW-Authenticate": "Bearer"}) from erro
