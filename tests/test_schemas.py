import pytest
from pydantic import ValidationError
from schemas.fornecedor import FornecedorCreate
from decimal import Decimal
from schemas.produto import ProdutoCreate
from schemas.usuario import (
    UsuarioCreate,
    UsuarioPermissaoUpdate,
    UsuarioLogin,
    UsuarioResponse
)
from datetime import datetime
from schemas.movimentacao import (
    MovimentacaoCreate,
    MovimentacaoResponse
)

from schemas.categoria import CategoriaCreate


# Testes de categorias
def test_categoria_valida():
    categoria = CategoriaCreate(
        nome="Eletrônicos",
        descricao="Produtos eletrônicos"
    )

    assert categoria.nome == "Eletrônicos"
    assert categoria.descricao == "Produtos eletrônicos"


def test_categoria_sem_nome():
    with pytest.raises(ValidationError):
        CategoriaCreate()


def test_categoria_nome_vazio():
    with pytest.raises(ValidationError):
        CategoriaCreate(nome="")


def test_categoria_nome_muito_longo():
    with pytest.raises(ValidationError):
        CategoriaCreate(nome="A" * 101)

# Testes de fornecedores
def test_fornecedor_valido():
    fornecedor = FornecedorCreate(
        nome="Fornecedor Teste",
        cnpj="12345678000190",
        email="teste@example.com"
    )

    assert fornecedor.nome == "Fornecedor Teste"
    assert fornecedor.cnpj == "12345678000190"
    assert fornecedor.email == "teste@example.com"


def test_fornecedor_cnpj_formatado():
    fornecedor = FornecedorCreate(
        nome="Fornecedor Teste",
        cnpj="12.345.678/0001-90"
    )

    assert fornecedor.cnpj == "12345678000190"


def test_fornecedor_cnpj_invalido():
    with pytest.raises(ValidationError):
        FornecedorCreate(
            nome="Fornecedor Teste",
            cnpj="123"
        )


def test_fornecedor_cnpj_com_letras():
    with pytest.raises(ValidationError):
        FornecedorCreate(
            nome="Fornecedor Teste",
            cnpj="ABCDEFGHIJKLMN"
        )


def test_fornecedor_email_invalido():
    with pytest.raises(ValidationError):
        FornecedorCreate(
            nome="Fornecedor Teste",
            cnpj="12345678000190",
            email="emailinvalido"
        )


def test_fornecedor_nome_vazio():
    with pytest.raises(ValidationError):
        FornecedorCreate(
            nome="",
            cnpj="12345678000190"
        )

# Testes de produtos
def test_produto_valido():
    produto = ProdutoCreate(
        nome="Monitor",
        sku="MON-001",
        preco="899.90",
        estoque_minimo=5,
        categoria_id=1,
        fornecedor_id=1
    )

    assert produto.nome == "Monitor"
    assert produto.sku == "MON-001"
    assert produto.preco == Decimal("899.90")
    assert produto.estoque_minimo == 5


def test_produto_preco_negativo():
    with pytest.raises(ValidationError):
        ProdutoCreate(
            nome="Monitor",
            sku="MON-001",
            preco="-100",
            categoria_id=1,
            fornecedor_id=1
        )


def test_produto_estoque_minimo_negativo():
    with pytest.raises(ValidationError):
        ProdutoCreate(
            nome="Monitor",
            sku="MON-001",
            preco="899.90",
            estoque_minimo=-5,
            categoria_id=1,
            fornecedor_id=1
        )


def test_produto_categoria_invalida():
    with pytest.raises(ValidationError):
        ProdutoCreate(
            nome="Monitor",
            sku="MON-001",
            preco="899.90",
            categoria_id=0,
            fornecedor_id=1
        )


def test_produto_fornecedor_invalido():
    with pytest.raises(ValidationError):
        ProdutoCreate(
            nome="Monitor",
            sku="MON-001",
            preco="899.90",
            categoria_id=1,
            fornecedor_id=0
        )


def test_produto_sku_vazio():
    with pytest.raises(ValidationError):
        ProdutoCreate(
            nome="Monitor",
            sku="",
            preco="899.90",
            categoria_id=1,
            fornecedor_id=1
        )


def test_produto_nome_vazio():
    with pytest.raises(ValidationError):
        ProdutoCreate(
            nome="",
            sku="MON-001",
            preco="899.90",
            categoria_id=1,
            fornecedor_id=1
        )


def test_produto_preco_casas_decimais():
    with pytest.raises(ValidationError):
        ProdutoCreate(
            nome="Monitor",
            sku="MON-001",
            preco="899.999",
            categoria_id=1,
            fornecedor_id=1
        )

# Testes de usuários
def test_usuario_valido():
    usuario = UsuarioCreate(
        nome="Usuario Teste",
        email="teste@example.com",
        senha="Teste12345"
    )

    assert usuario.nome == "Usuario Teste"
    assert usuario.email == "teste@example.com"
    assert usuario.senha.get_secret_value() == "Teste12345"


def test_usuario_nome_vazio():
    with pytest.raises(ValidationError):
        UsuarioCreate(
            nome="",
            email="teste@example.com",
            senha="Teste12345"
        )


def test_usuario_email_invalido():
    with pytest.raises(ValidationError):
        UsuarioCreate(
            nome="Usuario Teste",
            email="emailinvalido",
            senha="Teste12345"
        )


def test_usuario_senha_curta():
    with pytest.raises(ValidationError):
        UsuarioCreate(
            nome="Usuario Teste",
            email="teste@example.com",
            senha="123"
        )


def test_usuario_senha_muito_longa():
    with pytest.raises(ValidationError):
        UsuarioCreate(
            nome="Usuario Teste",
            email="teste@example.com",
            senha="A" * 129
        )


def test_usuario_permissao_admin():
    usuario = UsuarioPermissaoUpdate(
        permissao="admin",
        ativo=True
    )

    assert usuario.permissao == "admin"
    assert usuario.ativo is True


def test_usuario_permissao_operador():
    usuario = UsuarioPermissaoUpdate(
        permissao="operador",
        ativo=True
    )

    assert usuario.permissao == "operador"


def test_usuario_permissao_invalida():
    with pytest.raises(ValidationError):
        UsuarioPermissaoUpdate(
            permissao="gerente",
            ativo=True
        )


def test_usuario_login_valido():
    login = UsuarioLogin(
        email="teste@example.com",
        senha="Teste12345"
    )

    assert login.email == "teste@example.com"
    assert login.senha.get_secret_value() == "Teste12345"


def test_usuario_resposta_sem_senha():
    usuario = UsuarioResponse(
        id=1,
        nome="Usuario Teste",
        email="teste@example.com",
        permissao="operador",
        ativo=True
    )

    dados = usuario.model_dump()

    assert "senha" not in dados
    assert "senha_hash" not in dados

# Testes de movimentações
def test_movimentacao_entrada():
    movimentacao = MovimentacaoCreate(
        produto_id=1,
        tipo="entrada",
        quantidade=20
    )

    assert movimentacao.produto_id == 1
    assert movimentacao.tipo == "entrada"
    assert movimentacao.quantidade == 20


def test_movimentacao_saida():
    movimentacao = MovimentacaoCreate(
        produto_id=1,
        tipo="saida",
        quantidade=10
    )

    assert movimentacao.tipo == "saida"
    assert movimentacao.quantidade == 10


def test_movimentacao_quantidade_negativa():
    with pytest.raises(ValidationError):
        MovimentacaoCreate(
            produto_id=1,
            tipo="entrada",
            quantidade=-10
        )


def test_movimentacao_quantidade_zero():
    with pytest.raises(ValidationError):
        MovimentacaoCreate(
            produto_id=1,
            tipo="entrada",
            quantidade=0
        )


def test_movimentacao_tipo_invalido():
    with pytest.raises(ValidationError):
        MovimentacaoCreate(
            produto_id=1,
            tipo="transferencia",
            quantidade=10
        )


def test_movimentacao_produto_invalido():
    with pytest.raises(ValidationError):
        MovimentacaoCreate(
            produto_id=0,
            tipo="entrada",
            quantidade=10
        )


def test_movimentacao_com_observacao():
    movimentacao = MovimentacaoCreate(
        produto_id=1,
        tipo="entrada",
        quantidade=20,
        observacao="Reposição de estoque"
    )

    assert movimentacao.observacao == "Reposição de estoque"


def test_movimentacao_resposta():
    movimentacao = MovimentacaoResponse(
        id=1,
        produto_id=1,
        usuario_id=1,
        tipo="entrada",
        quantidade=20,
        data_movimentacao=datetime(2026, 11, 30)
    )

    assert movimentacao.id == 1
    assert movimentacao.usuario_id == 1
    assert isinstance(movimentacao.data_movimentacao, datetime)