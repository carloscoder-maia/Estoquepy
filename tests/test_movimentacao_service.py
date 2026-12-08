from datetime import timedelta
from decimal import Decimal

import pytest

from repositories.categoria import CategoriaRepository
from repositories.fornecedor import FornecedorRepository
from repositories.produto import ProdutoRepository
from schemas.categoria import CategoriaCreate
from schemas.fornecedor import FornecedorCreate
from schemas.movimentacao import MovimentacaoCreate
from schemas.produto import ProdutoCreate
from schemas.usuario import UsuarioCreate
from services.movimentacao import (
    EstoqueInsuficienteError,
    MovimentacaoNaoEncontradaError,
    MovimentacaoService,
)
from services.usuario import UsuarioService


@pytest.fixture
def service():
    return MovimentacaoService()


@pytest.fixture
def produto(db):
    categoria = CategoriaRepository().criar(
        db, CategoriaCreate(nome="Ferramentas")
    )
    fornecedor = FornecedorRepository().criar(
        db,
        FornecedorCreate(
            nome="Distribuidora Alfa",
            cnpj="12345678000195",
        ),
    )

    return ProdutoRepository().criar(
        db,
        ProdutoCreate(
            nome="Martelo",
            sku="MAR-MOV-001",
            preco=Decimal("39.90"),
            categoria_id=categoria.id,
            fornecedor_id=fornecedor.id,
        ),
    )


@pytest.fixture
def usuario(db):
    return UsuarioService().criar(
        db,
        UsuarioCreate(
            nome="Operador Teste",
            email="operador@example.com",
            senha="SenhaDeTeste123!",
        ),
    )


def test_registrar_entrada_aumenta_saldo(db, service, produto, usuario):
    dados = MovimentacaoCreate(
        produto_id=produto.id, tipo="entrada", quantidade=10
    )

    movimentacao = service.registrar(db, dados, usuario.id)

    assert movimentacao.id is not None
    assert movimentacao.produto_id == produto.id
    assert movimentacao.usuario_id == usuario.id
    assert movimentacao.tipo == "entrada"
    assert movimentacao.quantidade == 10
    db.refresh(produto)
    assert produto.quantidade == 10


def test_registrar_saida_reduz_saldo(db, service, produto, usuario):
    service.registrar(
        db,
        MovimentacaoCreate(
            produto_id=produto.id, tipo="entrada", quantidade=10
        ),
        usuario.id,
    )

    movimentacao = service.registrar(
        db,
        MovimentacaoCreate(
            produto_id=produto.id, tipo="saida", quantidade=4
        ),
        usuario.id,
    )

    assert movimentacao.tipo == "saida"
    assert movimentacao.quantidade == 4
    db.refresh(produto)
    assert produto.quantidade == 6


def test_rejeitar_saida_sem_estoque_suficiente(db, service, produto, usuario):
    entrada = service.registrar(
        db,
        MovimentacaoCreate(
            produto_id=produto.id, tipo="entrada", quantidade=3
        ),
        usuario.id,
    )
    entrada_id = entrada.id
    produto_id = produto.id

    with pytest.raises(EstoqueInsuficienteError, match="Disponível: 3"):
        service.registrar(
            db,
            MovimentacaoCreate(
                produto_id=produto_id, tipo="saida", quantidade=4
            ),
            usuario.id,
        )

    db.refresh(produto)
    assert produto.quantidade == 3

    historico = service.buscar_por_produto(db, produto_id)
    assert [movimentacao.id for movimentacao in historico] == [entrada_id]


def test_desfazer_alteracao_de_saldo_se_registro_falhar(
    db, service, produto, usuario, monkeypatch
):
    produto_id = produto.id
    dados = MovimentacaoCreate(
        produto_id=produto_id, tipo="entrada", quantidade=10
    )

    def falhar_ao_gravar(sessao, dados_movimentacao, usuario_id):
        # Confirma que o saldo já mudou antes de simular a falha.
        sessao.refresh(produto)
        assert produto.quantidade == 10
        raise RuntimeError("Falha simulada ao gravar movimentação")

    monkeypatch.setattr(service.repository, "criar", falhar_ao_gravar)

    with pytest.raises(RuntimeError, match="Falha simulada"):
        service.registrar(db, dados, usuario.id)

    db.refresh(produto)
    assert produto.quantidade == 0
    assert service.buscar_por_produto(db, produto_id) == []


def test_listar_e_filtrar_historico(db, service, produto, usuario):
    entrada = service.registrar(
        db,
        MovimentacaoCreate(
            produto_id=produto.id, tipo="entrada", quantidade=10
        ),
        usuario.id,
    )
    saida = service.registrar(
        db,
        MovimentacaoCreate(
            produto_id=produto.id, tipo="saida", quantidade=4
        ),
        usuario.id,
    )

    ids_do_produto = {entrada.id, saida.id}
    listadas = [
        item.id for item in service.listar(db)
        if item.id in ids_do_produto
    ]

    assert listadas == [saida.id, entrada.id]
    assert service.buscar_por_id(db, entrada.id).id == entrada.id

    por_produto = service.buscar_por_produto(db, produto.id)
    por_usuario = service.buscar_por_usuario(db, usuario.id)
    por_tipo = service.buscar_por_tipo(db, "saida")

    assert [item.id for item in por_produto] == [saida.id, entrada.id]
    assert [item.id for item in por_usuario] == [saida.id, entrada.id]
    assert saida.id in {item.id for item in por_tipo}
    assert all(item.tipo == "saida" for item in por_tipo)


def test_buscar_movimentacao_inexistente(db, service):
    with pytest.raises(MovimentacaoNaoEncontradaError):
        service.buscar_por_id(db, -1)


def test_buscar_historico_por_periodo(db, service, produto, usuario):
    movimentacao = service.registrar(
        db,
        MovimentacaoCreate(
            produto_id=produto.id, tipo="entrada", quantidade=5
        ),
        usuario.id,
    )
    instante = movimentacao.data_movimentacao
    intervalo = timedelta(seconds=1)

    a_partir_do_instante = service.buscar_por_periodo(
        db, instante, instante + intervalo
    )
    ate_o_instante = service.buscar_por_periodo(
        db, instante - intervalo, instante
    )

    assert movimentacao.id in {item.id for item in a_partir_do_instante}
    assert movimentacao.id not in {item.id for item in ate_o_instante}