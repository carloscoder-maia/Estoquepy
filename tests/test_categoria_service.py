import pytest

from schemas.categoria import CategoriaCreate, CategoriaUpdate
from services.categoria import (
    CategoriaDuplicadaError,
    CategoriaNaoEncontradaError,
    CategoriaService,
)


def test_criar_categoria(db):
    service = CategoriaService()
    dados = CategoriaCreate(
        nome="Ferramentas",
        descricao="Ferramentas manuais",
    )

    categoria = service.criar(db, dados)

    assert categoria.id is not None
    assert categoria.nome == dados.nome
    assert categoria.descricao == dados.descricao


def test_rejeitar_categoria_com_nome_duplicado(db):
    service = CategoriaService()
    dados = CategoriaCreate(nome="Ferramentas")
    service.criar(db, dados)

    with pytest.raises(CategoriaDuplicadaError):
        service.criar(db, dados)


def test_listar_categorias(db):
    service = CategoriaService()
    categoria = service.criar(db, CategoriaCreate(nome="Ferramentas"))

    categorias = service.listar(db)

    assert any(item.id == categoria.id for item in categorias)


def test_buscar_categoria_por_id(db):
    service = CategoriaService()
    categoria = service.criar(db, CategoriaCreate(nome="Ferramentas"))

    encontrada = service.buscar_por_id(db, categoria.id)

    assert encontrada.id == categoria.id
    assert encontrada.nome == "Ferramentas"


def test_buscar_categoria_inexistente(db):
    service = CategoriaService()

    with pytest.raises(CategoriaNaoEncontradaError):
        service.buscar_por_id(db, -1)


def test_atualizar_categoria_mantendo_o_nome(db):
    service = CategoriaService()
    categoria = service.criar(
        db,
        CategoriaCreate(nome="Ferramentas", descricao="Descrição inicial"),
    )

    atualizada = service.atualizar(
        db,
        categoria.id,
        CategoriaUpdate(nome="Ferramentas", descricao="Descrição atualizada"),
    )

    assert atualizada.nome == "Ferramentas"
    assert atualizada.descricao == "Descrição atualizada"


def test_rejeitar_atualizacao_para_nome_de_outra_categoria(db):
    service = CategoriaService()
    categoria = service.criar(db, CategoriaCreate(nome="Ferramentas"))
    service.criar(db, CategoriaCreate(nome="Eletrônicos"))

    with pytest.raises(CategoriaDuplicadaError):
        service.atualizar(
            db,
            categoria.id,
            CategoriaUpdate(nome="Eletrônicos"),
        )

    assert service.buscar_por_id(db, categoria.id).nome == "Ferramentas"


def test_excluir_categoria(db):
    service = CategoriaService()
    categoria = service.criar(db, CategoriaCreate(nome="Ferramentas"))
    categoria_id = categoria.id

    service.excluir(db, categoria_id)

    with pytest.raises(CategoriaNaoEncontradaError):
        service.buscar_por_id(db, categoria_id)