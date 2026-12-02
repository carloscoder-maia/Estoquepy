
from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from repositories.categoria import CategoriaRepository
from repositories.fornecedor import FornecedorRepository
from repositories.produto import ProdutoRepository
from repositories.usuario import UsuarioRepository
from repositories.movimentacao import MovimentacaoRepository

from schemas.categoria import CategoriaCreate
from schemas.fornecedor import FornecedorCreate
from schemas.produto import ProdutoCreate
from schemas.usuario import UsuarioCreate
from schemas.movimentacao import MovimentacaoCreate


# Preparar repository
@pytest.fixture
def repository():
    return MovimentacaoRepository()


# Preparar categoria
@pytest.fixture
def categoria(db):
    dados = CategoriaCreate(
        nome="Eletronicos Teste",
        descricao="Categoria de teste"
    )

    return CategoriaRepository().criar(db, dados)


# Preparar fornecedor
@pytest.fixture
def fornecedor(db):
    dados = FornecedorCreate(
        nome="Fornecedor Teste",
        cnpj="12345678000190",
        email="fornecedor@example.com"
    )

    return FornecedorRepository().criar(db, dados)


# Preparar produto
@pytest.fixture
def produto(db, categoria, fornecedor):
    dados = ProdutoCreate(
        nome="Monitor Teste",
        sku="MON-001",
        preco=Decimal("899.90"),
        estoque_minimo=5,
        categoria_id=categoria.id,
        fornecedor_id=fornecedor.id
    )

    return ProdutoRepository().criar(db, dados)


# Preparar usuário
@pytest.fixture
def usuario(db):
    dados = UsuarioCreate(
        nome="Usuario Teste",
        email="usuario@example.com",
        senha="SenhaTeste123"
    )

    return UsuarioRepository().criar(
        db, dados, "hash_simulado_teste"
    )


# Preparar movimentação
@pytest.fixture
def movimentacao(db, repository, produto, usuario):
    dados = MovimentacaoCreate(
        produto_id=produto.id,
        tipo="entrada",
        quantidade=20,
        observacao="Entrada de teste"
    )

    return repository.criar(
        db, dados, usuario.id
    )


# Testar entrada
def test_criar_entrada(db, movimentacao, produto, usuario):
    assert movimentacao.id is not None
    assert movimentacao.tipo == "entrada"
    assert movimentacao.quantidade == 20
    assert movimentacao.produto_id == produto.id
    assert movimentacao.usuario_id == usuario.id
    assert movimentacao.observacao == "Entrada de teste"


# Testar saída
def test_criar_saida(db, repository, produto, usuario):
    ProdutoRepository().atualizar_quantidade(
        db, produto, 20
    )

    dados = MovimentacaoCreate(
        produto_id=produto.id,
        tipo="saida",
        quantidade=5,
        observacao="Saida de teste"
    )

    resultado = repository.criar(
        db, dados, usuario.id
    )

    assert resultado.id is not None
    assert resultado.tipo == "saida"
    assert resultado.quantidade == 5


# Testar listagem
def test_listar_movimentacoes(db, repository, movimentacao):
    resultados = repository.listar(db)

    assert any(
        item.id == movimentacao.id
        for item in resultados
    )


# Testar busca por ID
def test_buscar_movimentacao_por_id(db, repository, movimentacao):
    resultado = repository.buscar_por_id(
        db, movimentacao.id
    )

    assert resultado is not None
    assert resultado.id == movimentacao.id


# Testar busca por produto
def test_buscar_por_produto(db, repository, movimentacao):
    resultados = repository.buscar_por_produto(
        db, movimentacao.produto_id
    )

    assert any(
        item.id == movimentacao.id
        for item in resultados
    )

    assert all(
        item.produto_id == movimentacao.produto_id
        for item in resultados
    )


# Testar busca por usuário
def test_buscar_por_usuario(db, repository, movimentacao):
    resultados = repository.buscar_por_usuario(
        db, movimentacao.usuario_id
    )

    assert any(
        item.id == movimentacao.id
        for item in resultados
    )

    assert all(
        item.usuario_id == movimentacao.usuario_id
        for item in resultados
    )


# Testar busca por tipo
def test_buscar_por_tipo(db, repository, movimentacao):
    entradas = repository.buscar_por_tipo(
        db, "entrada"
    )

    saidas = repository.buscar_por_tipo(
        db, "saida"
    )

    assert any(
        item.id == movimentacao.id
        for item in entradas
    )

    assert all(
        item.tipo == "entrada"
        for item in entradas
    )

    assert all(
        item.id != movimentacao.id
        for item in saidas
    )


# Testar busca por período
def test_buscar_por_periodo(db, repository, movimentacao):
    data = movimentacao.data_movimentacao

    inicio = data - timedelta(days=1)
    fim = data + timedelta(days=1)

    resultados = repository.buscar_por_periodo(
        db, inicio, fim
    )

    assert any(
        item.id == movimentacao.id
        for item in resultados
    )

    resultados_fora = repository.buscar_por_periodo(
        db, fim, fim + timedelta(days=1)
    )

    assert all(
        item.id != movimentacao.id
        for item in resultados_fora
    )


# Testar movimentação inexistente
def test_movimentacao_inexistente(db, repository):
    resultado = repository.buscar_por_id(db, -1)

    assert resultado is None


# Testar data automática
def test_data_movimentacao(movimentacao):
    assert movimentacao.data_movimentacao is not None

    assert isinstance(
        movimentacao.data_movimentacao,
        datetime
    )

    assert movimentacao.data_movimentacao.utcoffset() is not None


# Testar quantidade inválida
def test_quantidade_invalida(db, movimentacao):
    with pytest.raises(IntegrityError):
        movimentacao.quantidade = 0
        db.flush()

    db.rollback()


# Testar tipo inválido
def test_tipo_invalido(db, movimentacao):
    with pytest.raises(IntegrityError):
        movimentacao.tipo = "invalido"
        db.flush()

    db.rollback()


# Testar produto inexistente
def test_produto_inexistente(db, movimentacao):
    with pytest.raises(IntegrityError):
        movimentacao.produto_id = -1
        db.flush()

    db.rollback()


# Testar usuário inexistente
def test_usuario_inexistente(db, movimentacao):
    with pytest.raises(IntegrityError):
        movimentacao.usuario_id = -1
        db.flush()

    db.rollback()
