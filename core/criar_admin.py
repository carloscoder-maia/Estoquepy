from getpass import getpass

from pydantic import ValidationError
from sqlalchemy import select, text

from core.database import SessionLocal
from models.usuario import Usuario
from schemas.usuario import UsuarioCreate, UsuarioPermissaoUpdate
from services.usuario import UsuarioDuplicadoError, UsuarioService


class AdminExistenteError(ValueError):
    pass


def criar_primeiro_admin(dados: UsuarioCreate) -> None:
    service = UsuarioService()
    with SessionLocal.begin() as db:
        db.execute(text("LOCK TABLE usuarios IN SHARE ROW EXCLUSIVE MODE"))
        admin = db.scalar(
            select(Usuario.id)
            .where(Usuario.permissao == "admin", Usuario.ativo.is_(True))
            .limit(1)
        )
        if admin is not None:
            raise AdminExistenteError("O banco já tem um administrador ativo.")

        usuario = service.criar(db, dados)
        service.repository.atualizar_permissao(
            db, usuario, UsuarioPermissaoUpdate(permissao="admin", ativo=True)
        )


def main() -> None:
    nome = input("Nome: ").strip()
    email = input("E-mail: ").strip()
    senha = getpass("Senha: ")

    if senha != getpass("Confirme a senha: "):
        raise SystemExit("As senhas são diferentes.")

    try:
        dados = UsuarioCreate(nome=nome, email=email, senha=senha)
    except ValidationError:
        raise SystemExit("Confira o nome, o e-mail e a senha de 8 a 128 caracteres.") from None

    try:
        criar_primeiro_admin(dados)
    except (UsuarioDuplicadoError, ValueError) as erro:
        raise SystemExit(str(erro)) from None

    print("Administrador criado.")


if __name__ == "__main__":
    main()
