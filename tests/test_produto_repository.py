
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from repositories.categoria import CategoriaRepository
from repositories.fornecedor import FornecedorRepository
from repositories.produto import ProdutoRepository

from schemas.categoria import CategoriaCreate
from schemas.fornecedor import FornecedorCreate
from schemas.produto import ProdutoCreate, ProdutoUpdate


# Preparar repository
@pytest.fixture
def repository():
    return ProdutoRepository()


# Preparar categoria
@pytest.fixture
def categoria(db):
    dados = CategoriaCreate(
        nome="Eletronicos Teste",
        descricao="Categoria de produtos"
    )

    return CategoriaRepository().criar(db, dados)


# Preparar fornecedor
@pytest.fixture
def fornecedor(db):
    dados = FornecedorCreate(
        nome="Fornecedor de Eletronicos",
        cnpj="12345678000190",
        email="fornecedor@example.com"
    )

    return FornecedorRepository().criar(db, dados)


# Preparar produto
@pytest.fixture
def produto(db, repository, categoria, fornecedor):
    dados = ProdutoCreate(
        nome="Monitor Teste",
        sku="MON-001",
        descricao="Monitor de teste",
        preco=Decimal("899.90"),
        estoque_minimo=5,
        categoria_id=categoria.id,
        fornecedor_id=fornecedor.id
    )

    return repository.criar(db, dados)


# Testar cadastro
def test_criar_produto(db, produto):
    assert produto.id is not None
    assert produto.nome == "Monitor Teste"
    assert produto.sku == "MON-001"
    assert produto.preco == Decimal("899.90")
    assert produto.quantidade == 0
    assert produto.estoque_minimo == 5


# Testar listagem
def test_listar_produtos(db, repository, produto):
    produtos = repository.listar(db)

    assert any(
        item.id == produto.id
        for item in produtos
    )


# Testar busca por ID
def test_buscar_produto_por_id(db, repository, produto):
    resultado = repository.buscar_por_id(
        db, produto.id
    )

    assert resultado is not None
    assert resultado.id == produto.id


# Testar busca por SKU
def test_buscar_produto_por_sku(db, repository, produto):
    resultado = repository.buscar_por_sku(
        db, produto.sku
    )

    assert resultado is not None
    assert resultado.id == produto.id


# Testar busca parcial por nome
def test_buscar_produto_por_nome(db, repository, produto):
    resultados = repository.buscar_por_nome(
        db, "monitor"
    )

    assert any(
        item.id == produto.id
        for item in resultados
    )


# Testar busca por categoria
def test_buscar_produto_por_categoria(db, repository, produto):
    resultados = repository.buscar_por_categoria(
        db, produto.categoria_id
    )

    assert any(
        item.id == produto.id
        for item in resultados
    )


# Testar busca por fornecedor
def test_buscar_produto_por_fornecedor(db, repository, produto):
    resultados = repository.buscar_por_fornecedor(
        db, produto.fornecedor_id
    )

    assert any(
        item.id == produto.id
        for item in resultados
    )


# Testar atualização
def test_atualizar_produto(db, repository, produto):
    dados = ProdutoUpdate(
        nome="Monitor Atualizado",
        sku=produto.sku,
        descricao="Descricao atualizada",
        preco=Decimal("999.90"),
        estoque_minimo=10,
        categoria_id=produto.categoria_id,
        fornecedor_id=produto.fornecedor_id
    )

    resultado = repository.atualizar(
        db, produto, dados
    )

    assert resultado.nome == "Monitor Atualizado"
    assert resultado.preco == Decimal("999.90")
    assert resultado.estoque_minimo == 10
    assert resultado.quantidade == 0


# Testar exclusão
def test_excluir_produto(db, repository, produto):
    produto_id = produto.id

    repository.excluir(db, produto)

    resultado = repository.buscar_por_id(
        db, produto_id
    )

    assert resultado is None


# Testar produto inexistente
def test_produto_inexistente(db, repository):
    resultado = repository.buscar_por_id(db, -1)

    assert resultado is None


# Testar SKU duplicado
def test_produto_sku_duplicado(db, repository, produto):
    dados = ProdutoCreate(
        nome="Outro Monitor",
        sku=produto.sku,
        preco=Decimal("500.00"),
        estoque_minimo=5,
        categoria_id=produto.categoria_id,
        fornecedor_id=produto.fornecedor_id
    )

    with pytest.raises(IntegrityError):
        repository.criar(db, dados)

    db.rollback()


# Testar estoque baixo
def test_listar_estoque_baixo(db, repository, produto):
    for quantidade, esperado in [(0, True), (5, True), (6, False)]:
        repository.atualizar_quantidade(
            db, produto, quantidade
        )

        resultados = repository.listar_estoque_baixo(db)

        encontrado = any(
            item.id == produto.id
            for item in resultados
        )

        assert encontrado == esperado


# Testar atualização de quantidade
def test_atualizar_quantidade(db, repository, produto):
    resultado = repository.atualizar_quantidade(
        db, produto, 20
    )

    assert resultado.quantidade == 20


# Testar busca para movimentação
def test_buscar_para_movimentacao(db, repository, produto):
    resultado = repository.buscar_para_movimentacao(
        db, produto.id
    )

    assert resultado is not None
    assert resultado.id == produto.id


# Testar quantidade negativa
def test_quantidade_negativa(db, repository, produto):
    with pytest.raises(IntegrityError):
        repository.atualizar_quantidade(
            db, produto, -1
        )

    db.rollback()
