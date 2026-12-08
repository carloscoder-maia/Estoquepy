import pytest
from pwdlib import PasswordHash

from repositories.usuario import UsuarioRepository
from schemas.usuario import UsuarioCreate, UsuarioUpdate
from services.usuario import (
    UsuarioDuplicadoError,
    UsuarioNaoEncontradoError,
    UsuarioService,
)


@pytest.fixture
def service():
    return UsuarioService()


@pytest.fixture
def usuario(db, service):
    return service.criar(
        db,
        UsuarioCreate(
            nome="Carlos Teste",
            email="carlos@example.com",
            senha="SenhaDeTeste123!",
        ),
    )


def test_criar_usuario_com_senha_protegida(usuario):
    senha = "SenhaDeTeste123!"

    assert usuario.id is not None
    assert usuario.nome == "Carlos Teste"
    assert usuario.email == "carlos@example.com"
    assert usuario.permissao == "operador"
    assert usuario.ativo is True
    assert usuario.senha_hash != senha

    verificador = PasswordHash.recommended()
    assert verificador.verify(senha, usuario.senha_hash)
    assert not verificador.verify("OutraSenha123!", usuario.senha_hash)


def test_rejeitar_email_duplicado_e_preservar_sessao(db, service, usuario):
    with pytest.raises(UsuarioDuplicadoError, match="e-mail"):
        service.criar(
            db,
            UsuarioCreate(
                nome="Segundo Usuário",
                email=usuario.email,
                senha="OutraSenha123!",
            ),
        )

    outro_usuario = service.criar(
        db,
        UsuarioCreate(
            nome="Outro Usuário",
            email="outro@example.com",
            senha="SenhaDeTeste123!",
        ),
    )

    assert outro_usuario.id is not None
    assert outro_usuario.email == "outro@example.com"


def test_listar_usuarios(db, service, usuario):
    usuarios = service.listar(db)

    assert any(item.id == usuario.id for item in usuarios)


def test_buscar_usuario_por_id(db, service, usuario):
    encontrado = service.buscar_por_id(db, usuario.id)

    assert encontrado.id == usuario.id


def test_buscar_usuario_com_id_inexistente(db, service):
    with pytest.raises(UsuarioNaoEncontradoError):
        service.buscar_por_id(db, -1)


def test_buscar_usuario_por_email(db, service, usuario):
    encontrado = service.buscar_por_email(db, usuario.email)

    assert encontrado is not None
    assert encontrado.id == usuario.id
    assert service.buscar_por_email(db, "inexistente@example.com") is None


def test_buscar_usuarios_por_parte_do_nome(db, service, usuario):
    outro = service.criar(
        db,
        UsuarioCreate(
            nome="Mariana Teste",
            email="mariana@example.com",
            senha="SenhaDeTeste123!",
        ),
    )

    encontrados = service.buscar_por_nome(db, "CARL")
    ids_encontrados = {item.id for item in encontrados}

    assert usuario.id in ids_encontrados
    assert outro.id not in ids_encontrados


def test_listar_apenas_usuarios_ativos(db, service, usuario):
    inativo = service.criar(
        db,
        UsuarioCreate(
            nome="Usuário Inativo",
            email="inativo@example.com",
            senha="SenhaDeTeste123!",
        ),
    )
    UsuarioRepository().desativar(db, inativo)

    ativos = service.listar_ativos(db)
    ids_ativos = {item.id for item in ativos}

    assert usuario.id in ids_ativos
    assert inativo.id not in ids_ativos


def test_atualizar_nome_e_email_do_usuario(db, service, usuario):
    usuario_id = usuario.id
    senha_hash_original = usuario.senha_hash

    atualizado = service.atualizar(
        db,
        usuario_id,
        UsuarioUpdate(
            nome="Carlos Atualizado",
            email="carlos.atualizado@example.com",
        ),
    )

    assert atualizado.id == usuario_id
    assert atualizado.nome == "Carlos Atualizado"
    assert atualizado.email == "carlos.atualizado@example.com"
    assert atualizado.senha_hash == senha_hash_original


def test_rejeitar_atualizacao_para_email_de_outro_usuario(
    db, service, usuario
):
    usuario_id = usuario.id
    outro = service.criar(
        db,
        UsuarioCreate(
            nome="Mariana Teste",
            email="mariana@example.com",
            senha="SenhaDeTeste123!",
        ),
    )

    with pytest.raises(UsuarioDuplicadoError, match="e-mail"):
        service.atualizar(
            db,
            usuario_id,
            UsuarioUpdate(nome="Nome alterado", email=outro.email),
        )

    preservado = service.buscar_por_id(db, usuario_id)

    assert preservado.nome == "Carlos Teste"
    assert preservado.email == "carlos@example.com"


def test_desativar_usuario_e_manter_cadastro(db, service, usuario):
    usuario_id = usuario.id

    desativado = service.desativar(db, usuario_id)

    assert desativado.ativo is False
    assert service.buscar_por_id(db, usuario_id).ativo is False

    ids_ativos = {item.id for item in service.listar_ativos(db)}
    assert usuario_id not in ids_ativos