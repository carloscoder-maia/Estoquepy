from decimal import Decimal

import pytest

from repositories.categoria import CategoriaRepository
from repositories.fornecedor import FornecedorRepository
from repositories.produto import ProdutoRepository
from schemas.categoria import CategoriaCreate
from schemas.fornecedor import FornecedorCreate
from schemas.produto import ProdutoCreate, ProdutoUpdate
from services.produto import (
    ProdutoDuplicadoError,
    ProdutoNaoEncontradoError,
    ProdutoService,
    VinculoProdutoInvalidoError,
)


@pytest.fixture
def dados_produto(db):
    categoria = CategoriaRepository().criar(
        db,
        CategoriaCreate(nome="Ferramentas"),
    )
    fornecedor = FornecedorRepository().criar(
        db,
        FornecedorCreate(
            nome="Distribuidora Alfa",
            cnpj="12345678000195",
        ),
    )

    return ProdutoCreate(
        nome="Martelo",
        sku="MAR-001",
        preco=Decimal("39.90"),
        estoque_minimo=5,
        categoria_id=categoria.id,
        fornecedor_id=fornecedor.id,
    )


def test_criar_produto_com_quantidade_zero(db, dados_produto):
    produto = ProdutoService().criar(db, dados_produto)

    assert produto.id is not None
    assert produto.sku == "MAR-001"
    assert produto.preco == Decimal("39.90")
    assert produto.quantidade == 0
    assert produto.estoque_minimo == 5
    assert produto.categoria_id == dados_produto.categoria_id
    assert produto.fornecedor_id == dados_produto.fornecedor_id


def test_rejeitar_sku_duplicado_e_preservar_sessao(db, dados_produto):
    service = ProdutoService()
    service.criar(db, dados_produto)

    with pytest.raises(ProdutoDuplicadoError, match="SKU"):
        service.criar(db, dados_produto)

    outros_dados = dados_produto.model_dump()
    outros_dados["sku"] = "MAR-002"
    outro_produto = service.criar(db, ProdutoCreate(**outros_dados))

    assert outro_produto.id is not None
    assert outro_produto.sku == "MAR-002"


@pytest.mark.parametrize(
    ("campo", "mensagem"),
    [
        ("categoria_id", "Categoria com ID"),
        ("fornecedor_id", "Fornecedor com ID"),
    ],
)
def test_rejeitar_produto_com_vinculo_inexistente(
    db, dados_produto, campo, mensagem
):
    dados = dados_produto.model_dump()
    dados[campo] = 2_147_483_647

    with pytest.raises(VinculoProdutoInvalidoError, match=mensagem):
        ProdutoService().criar(db, ProdutoCreate(**dados))


@pytest.mark.parametrize(
    ("metodo", "argumentos"),
    [
        ("listar", ()),
        ("buscar_por_nome", ("MARTE",)),
        ("listar_estoque_baixo", ()),
    ],
)
def test_listar_produto(db, dados_produto, metodo, argumentos):
    service = ProdutoService()
    produto = service.criar(db, dados_produto)

    encontrados = getattr(service, metodo)(db, *argumentos)

    assert any(item.id == produto.id for item in encontrados)


def test_buscar_produto_por_id_e_sku(db, dados_produto):
    service = ProdutoService()
    produto = service.criar(db, dados_produto)

    assert service.buscar_por_id(db, produto.id).id == produto.id
    assert service.buscar_por_sku(db, produto.sku).id == produto.id


@pytest.mark.parametrize(
    ("metodo", "chave"),
    [
        ("buscar_por_id", -1),
        ("buscar_por_sku", "SKU-INEXISTENTE"),
    ],
)
def test_buscar_produto_inexistente(db, metodo, chave):
    service = ProdutoService()

    with pytest.raises(ProdutoNaoEncontradoError):
        getattr(service, metodo)(db, chave)


def test_filtrar_produtos_por_categoria_e_fornecedor(db, dados_produto):
    service = ProdutoService()
    produto = service.criar(db, dados_produto)

    por_categoria = service.buscar_por_categoria(db, produto.categoria_id)
    por_fornecedor = service.buscar_por_fornecedor(db, produto.fornecedor_id)

    assert any(item.id == produto.id for item in por_categoria)
    assert any(item.id == produto.id for item in por_fornecedor)
    assert service.buscar_por_categoria(db, -1) == []
    assert service.buscar_por_fornecedor(db, -1) == []


def test_atualizar_produto_preservando_o_estoque(db, dados_produto):
    service = ProdutoService()
    produto = service.criar(db, dados_produto)
    ProdutoRepository().atualizar_quantidade(db, produto, 10)

    dados = dados_produto.model_dump()
    dados["nome"] = "Martelo profissional"
    dados["preco"] = Decimal("49.90")

    atualizado = service.atualizar(db, produto.id, ProdutoUpdate(**dados))

    assert atualizado.nome == "Martelo profissional"
    assert atualizado.preco == Decimal("49.90")
    assert atualizado.sku == "MAR-001"
    assert atualizado.quantidade == 10


def test_rejeitar_atualizacao_para_sku_de_outro_produto(db, dados_produto):
    service = ProdutoService()
    produto = service.criar(db, dados_produto)
    produto_id = produto.id

    dados = dados_produto.model_dump()
    dados["sku"] = "MAR-002"
    service.criar(db, ProdutoCreate(**dados))

    dados["nome"] = "Nome alterado"
    with pytest.raises(ProdutoDuplicadoError, match="SKU"):
        service.atualizar(db, produto_id, ProdutoUpdate(**dados))

    preservado = service.buscar_por_id(db, produto_id)

    assert preservado.nome == "Martelo"
    assert preservado.sku == "MAR-001"


@pytest.mark.parametrize(
    ("campo", "mensagem"),
    [
        ("categoria_id", "Categoria com ID"),
        ("fornecedor_id", "Fornecedor com ID"),
    ],
)
def test_rejeitar_atualizacao_com_vinculo_inexistente(
    db, dados_produto, campo, mensagem
):
    service = ProdutoService()
    produto = service.criar(db, dados_produto)
    produto_id = produto.id

    dados = dados_produto.model_dump()
    dados[campo] = 2_147_483_647

    with pytest.raises(VinculoProdutoInvalidoError, match=mensagem):
        service.atualizar(db, produto_id, ProdutoUpdate(**dados))

    preservado = service.buscar_por_id(db, produto_id)
    assert getattr(preservado, campo) == getattr(dados_produto, campo)


def test_excluir_produto(db, dados_produto):
    service = ProdutoService()
    produto = service.criar(db, dados_produto)
    produto_id = produto.id

    service.excluir(db, produto_id)

    with pytest.raises(ProdutoNaoEncontradoError):
        service.buscar_por_id(db, produto_id)