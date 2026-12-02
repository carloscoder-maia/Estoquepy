
import pytest
from sqlalchemy.exc import IntegrityError

from repositories.usuario import UsuarioRepository

from schemas.usuario import (
    UsuarioCreate,
    UsuarioUpdate,
    UsuarioPermissaoUpdate
)


# Preparar repository
@pytest.fixture
def repository():
    return UsuarioRepository()


# Preparar usuário de teste
@pytest.fixture
def usuario(db, repository):
    dados = UsuarioCreate(
        nome="Usuario Teste",
        email="usuario@example.com",
        senha="SenhaTeste123"
    )

    return repository.criar(
        db, dados, "hash_simulado_teste"
    )


# Testar cadastro
def test_criar_usuario(db, usuario):
    assert usuario.id is not None
    assert usuario.nome == "Usuario Teste"
    assert usuario.email == "usuario@example.com"
    assert usuario.senha_hash == "hash_simulado_teste"


# Testar permissão inicial
def test_permissao_inicial(usuario):
    assert usuario.permissao == "operador"


# Testar status inicial
def test_status_inicial(usuario):
    assert usuario.ativo is True


# Testar listagem
def test_listar_usuarios(db, repository, usuario):
    usuarios = repository.listar(db)

    assert any(
        item.id == usuario.id
        for item in usuarios
    )


# Testar busca por ID
def test_buscar_usuario_por_id(db, repository, usuario):
    resultado = repository.buscar_por_id(
        db, usuario.id
    )

    assert resultado is not None
    assert resultado.id == usuario.id


# Testar busca por e-mail
def test_buscar_usuario_por_email(db, repository, usuario):
    resultado = repository.buscar_por_email(
        db, usuario.email
    )

    assert resultado is not None
    assert resultado.id == usuario.id


# Testar busca parcial por nome
def test_buscar_usuario_por_nome(db, repository, usuario):
    resultados = repository.buscar_por_nome(
        db, "teste"
    )

    assert any(
        item.id == usuario.id
        for item in resultados
    )


# Testar listagem de usuários ativos
def test_listar_usuarios_ativos(db, repository, usuario):
    resultados = repository.listar_ativos(db)

    assert any(
        item.id == usuario.id
        for item in resultados
    )

    repository.desativar(db, usuario)

    resultados = repository.listar_ativos(db)

    assert all(
        item.id != usuario.id
        for item in resultados
    )


# Testar atualização cadastral
def test_atualizar_usuario(db, repository, usuario):
    dados = UsuarioUpdate(
        nome="Usuario Atualizado",
        email="atualizado@example.com"
    )

    resultado = repository.atualizar(
        db, usuario, dados
    )

    assert resultado.nome == "Usuario Atualizado"
    assert resultado.email == "atualizado@example.com"
    assert resultado.permissao == "operador"
    assert resultado.senha_hash == "hash_simulado_teste"


# Testar atualização de senha
def test_atualizar_senha(db, repository, usuario):
    novo_hash = "novo_hash_simulado_teste"

    resultado = repository.atualizar_senha(
        db, usuario, novo_hash
    )

    assert resultado.senha_hash == novo_hash


# Testar atualização de permissões
def test_atualizar_permissao(db, repository, usuario):
    dados = UsuarioPermissaoUpdate(
        permissao="admin",
        ativo=True
    )

    resultado = repository.atualizar_permissao(
        db, usuario, dados
    )

    assert resultado.permissao == "admin"
    assert resultado.ativo is True


# Testar desativação
def test_desativar_usuario(db, repository, usuario):
    usuario_id = usuario.id

    repository.desativar(db, usuario)

    resultado = repository.buscar_por_id(
        db, usuario_id
    )

    assert resultado is not None
    assert resultado.ativo is False


# Testar usuário inexistente
def test_usuario_inexistente(db, repository):
    resultado = repository.buscar_por_id(db, -1)

    assert resultado is None


# Testar e-mail duplicado
def test_usuario_email_duplicado(db, repository, usuario):
    dados = UsuarioCreate(
        nome="Outro Usuario",
        email=usuario.email,
        senha="OutraSenha123"
    )

    with pytest.raises(IntegrityError):
        repository.criar(
            db, dados, "outro_hash_simulado"
        )

    db.rollback()


# Testar permissão inválida no banco
def test_permissao_invalida(db, usuario):
    with pytest.raises(IntegrityError):
        usuario.permissao = "superusuario"
        db.flush()

    db.rollback()
