
import pytest
from sqlalchemy.exc import IntegrityError

from repositories.categoria import CategoriaRepository
from schemas.categoria import CategoriaCreate, CategoriaUpdate


# Preparar repository
@pytest.fixture
def repository():
    return CategoriaRepository()


# Preparar categoria de teste
@pytest.fixture
def categoria(db, repository):
    dados = CategoriaCreate(
        nome="Eletronicos Teste",
        descricao="Categoria para testes"
    )

    return repository.criar(db, dados)


# Testar cadastro
def test_criar_categoria(db, categoria):
    assert categoria.id is not None
    assert categoria.nome == "Eletronicos Teste"
    assert categoria.descricao == "Categoria para testes"


# Testar listagem
def test_listar_categorias(db, repository, categoria):
    categorias = repository.listar(db)

    assert any(
        item.id == categoria.id
        for item in categorias
    )


# Testar busca por ID
def test_buscar_categoria_por_id(db, repository, categoria):
    resultado = repository.buscar_por_id(
        db, categoria.id
    )

    assert resultado is not None
    assert resultado.id == categoria.id


# Testar busca por nome
def test_buscar_categoria_por_nome(db, repository, categoria):
    resultado = repository.buscar_por_nome(
        db, categoria.nome
    )

    assert resultado is not None
    assert resultado.id == categoria.id


# Testar atualização
def test_atualizar_categoria(db, repository, categoria):
    dados = CategoriaUpdate(
        nome="Informatica Teste",
        descricao="Descricao atualizada"
    )

    resultado = repository.atualizar(
        db, categoria, dados
    )

    assert resultado.nome == "Informatica Teste"
    assert resultado.descricao == "Descricao atualizada"


# Testar exclusão
def test_excluir_categoria(db, repository, categoria):
    categoria_id = categoria.id

    repository.excluir(db, categoria)

    resultado = repository.buscar_por_id(
        db, categoria_id
    )

    assert resultado is None


# Testar categoria inexistente
def test_categoria_inexistente(db, repository):
    resultado = repository.buscar_por_id(db, -1)

    assert resultado is None


# Testar categoria duplicada
def test_categoria_duplicada(db, repository, categoria):
    dados = CategoriaCreate(
        nome=categoria.nome,
        descricao="Categoria duplicada"
    )

    with pytest.raises(IntegrityError):
        repository.criar(db, dados)

    db.rollback()
