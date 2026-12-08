import pytest

from schemas.fornecedor import FornecedorCreate, FornecedorUpdate
from services.fornecedor import (
    FornecedorDuplicadoError,
    FornecedorNaoEncontradoError,
    FornecedorService,
)


def test_criar_fornecedor_com_cnpj_formatado(db):
    service = FornecedorService()
    dados = FornecedorCreate(
        nome="Fornecedor de Ferramentas",
        cnpj="12.345.678/0001-95",
    )

    fornecedor = service.criar(db, dados)

    assert fornecedor.id is not None
    assert fornecedor.nome == "Fornecedor de Ferramentas"
    assert fornecedor.cnpj == "12345678000195"


def test_rejeitar_cnpj_duplicado_e_preservar_sessao(db):
    service = FornecedorService()
    service.criar(
        db,
        FornecedorCreate(
            nome="Primeiro Fornecedor",
            cnpj="12.345.678/0001-95",
        ),
    )

    with pytest.raises(FornecedorDuplicadoError, match="CNPJ"):
        service.criar(
            db,
            FornecedorCreate(
                nome="Fornecedor Duplicado",
                cnpj="12345678000195",
            ),
        )

    fornecedor = service.criar(
        db,
        FornecedorCreate(
            nome="Outro Fornecedor",
            cnpj="11.222.333/0001-81",
        ),
    )

    assert fornecedor.id is not None
    assert fornecedor.cnpj == "11222333000181"


def test_listar_fornecedores(db):
    service = FornecedorService()
    fornecedor = service.criar(
        db,
        FornecedorCreate(nome="Distribuidora Alfa", cnpj="12345678000195"),
    )

    fornecedores = service.listar(db)

    assert any(item.id == fornecedor.id for item in fornecedores)


def test_buscar_fornecedor_por_id(db):
    service = FornecedorService()
    fornecedor = service.criar(
        db,
        FornecedorCreate(nome="Distribuidora Alfa", cnpj="12345678000195"),
    )

    encontrado = service.buscar_por_id(db, fornecedor.id)

    assert encontrado.id == fornecedor.id
    assert encontrado.nome == "Distribuidora Alfa"


def test_buscar_fornecedor_inexistente(db):
    service = FornecedorService()

    with pytest.raises(FornecedorNaoEncontradoError):
        service.buscar_por_id(db, -1)


def test_buscar_fornecedores_por_parte_do_nome(db):
    service = FornecedorService()
    correspondente = service.criar(
        db,
        FornecedorCreate(nome="Distribuidora Alfa", cnpj="12345678000195"),
    )
    outro = service.criar(
        db,
        FornecedorCreate(nome="Ferragens Beta", cnpj="11222333000181"),
    )

    encontrados = service.buscar_por_nome(db, "ALFA")
    ids_encontrados = {fornecedor.id for fornecedor in encontrados}

    assert correspondente.id in ids_encontrados
    assert outro.id not in ids_encontrados


def test_atualizar_fornecedor_mantendo_o_cnpj(db):
    service = FornecedorService()
    fornecedor = service.criar(
        db,
        FornecedorCreate(nome="Distribuidora Alfa", cnpj="12345678000195"),
    )
    fornecedor_id = fornecedor.id

    atualizado = service.atualizar(
        db,
        fornecedor_id,
        FornecedorUpdate(
            nome="Distribuidora Alfa Ltda",
            cnpj="12.345.678/0001-95",
        ),
    )

    assert atualizado.id == fornecedor_id
    assert atualizado.nome == "Distribuidora Alfa Ltda"
    assert atualizado.cnpj == "12345678000195"


def test_rejeitar_atualizacao_para_cnpj_de_outro_fornecedor(db):
    service = FornecedorService()
    fornecedor = service.criar(
        db,
        FornecedorCreate(nome="Distribuidora Alfa", cnpj="12345678000195"),
    )
    fornecedor_id = fornecedor.id
    service.criar(
        db,
        FornecedorCreate(nome="Ferragens Beta", cnpj="11222333000181"),
    )

    with pytest.raises(FornecedorDuplicadoError, match="CNPJ"):
        service.atualizar(
            db,
            fornecedor_id,
            FornecedorUpdate(nome="Nome alterado", cnpj="11222333000181"),
        )

    preservado = service.buscar_por_id(db, fornecedor_id)

    assert preservado.nome == "Distribuidora Alfa"
    assert preservado.cnpj == "12345678000195"


def test_excluir_fornecedor(db):
    service = FornecedorService()
    fornecedor = service.criar(
        db,
        FornecedorCreate(nome="Distribuidora Alfa", cnpj="12345678000195"),
    )
    fornecedor_id = fornecedor.id

    service.excluir(db, fornecedor_id)

    with pytest.raises(FornecedorNaoEncontradoError):
        service.buscar_por_id(db, fornecedor_id)