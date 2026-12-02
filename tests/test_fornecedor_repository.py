
import pytest
from sqlalchemy.exc import IntegrityError

from repositories.fornecedor import FornecedorRepository
from schemas.fornecedor import FornecedorCreate, FornecedorUpdate


# Preparar repository
@pytest.fixture
def repository():
    return FornecedorRepository()


# Preparar fornecedor de teste
@pytest.fixture
def fornecedor(db, repository):
    dados = FornecedorCreate(
        nome="Fornecedor Industrial Teste",
        cnpj="12345678000190",
        email="fornecedor@example.com",
        telefone="19999999999",
        endereco="Rua Teste, 100"
    )

    return repository.criar(db, dados)


# Testar cadastro
def test_criar_fornecedor(db, fornecedor):
    assert fornecedor.id is not None
    assert fornecedor.nome == "Fornecedor Industrial Teste"
    assert fornecedor.cnpj == "12345678000190"
    assert fornecedor.email == "fornecedor@example.com"


# Testar listagem
def test_listar_fornecedores(db, repository, fornecedor):
    fornecedores = repository.listar(db)

    assert any(
        item.id == fornecedor.id
        for item in fornecedores
    )


# Testar busca por ID
def test_buscar_fornecedor_por_id(db, repository, fornecedor):
    resultado = repository.buscar_por_id(
        db, fornecedor.id
    )

    assert resultado is not None
    assert resultado.id == fornecedor.id


# Testar busca por CNPJ
def test_buscar_fornecedor_por_cnpj(db, repository, fornecedor):
    resultado = repository.buscar_por_cnpj(
        db, fornecedor.cnpj
    )

    assert resultado is not None
    assert resultado.id == fornecedor.id


# Testar busca parcial por nome
def test_buscar_fornecedor_por_nome(db, repository, fornecedor):
    resultados = repository.buscar_por_nome(
        db, "industrial"
    )

    assert any(
        item.id == fornecedor.id
        for item in resultados
    )


# Testar atualização
def test_atualizar_fornecedor(db, repository, fornecedor):
    dados = FornecedorUpdate(
        nome="Fornecedor Atualizado",
        cnpj=fornecedor.cnpj,
        email="atualizado@example.com",
        telefone="19888888888",
        endereco="Rua Atualizada, 200"
    )

    resultado = repository.atualizar(
        db, fornecedor, dados
    )

    assert resultado.nome == "Fornecedor Atualizado"
    assert resultado.email == "atualizado@example.com"
    assert resultado.telefone == "19888888888"
    assert resultado.endereco == "Rua Atualizada, 200"


# Testar exclusão
def test_excluir_fornecedor(db, repository, fornecedor):
    fornecedor_id = fornecedor.id

    repository.excluir(db, fornecedor)

    resultado = repository.buscar_por_id(
        db, fornecedor_id
    )

    assert resultado is None


# Testar fornecedor inexistente
def test_fornecedor_inexistente(db, repository):
    resultado = repository.buscar_por_id(db, -1)

    assert resultado is None


# Testar CNPJ duplicado
def test_fornecedor_cnpj_duplicado(db, repository, fornecedor):
    dados = FornecedorCreate(
        nome="Outro Fornecedor",
        cnpj=fornecedor.cnpj,
        email="outro@example.com"
    )

    with pytest.raises(IntegrityError):
        repository.criar(db, dados)

    db.rollback()
