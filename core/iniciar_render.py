import os

from pydantic import ValidationError

from core.criar_admin import AdminExistenteError, criar_primeiro_admin
from schemas.usuario import UsuarioCreate
from services.usuario import UsuarioDuplicadoError


def main() -> None:
    email = os.getenv("ADMIN_EMAIL")
    senha = os.getenv("ADMIN_PASSWORD")
    if not email and not senha:
        return
    if not email or not senha:
        raise SystemExit("Configure ADMIN_EMAIL e ADMIN_PASSWORD juntos.")

    try:
        dados = UsuarioCreate(nome="Administrador", email=email, senha=senha)
    except ValidationError:
        raise SystemExit("Confira o e-mail inicial e use uma senha de 8 a 128 caracteres.") from None

    try:
        criar_primeiro_admin(dados)
    except AdminExistenteError:
        return
    except UsuarioDuplicadoError:
        raise SystemExit("O e-mail inicial já pertence a outro usuário.") from None

    print("Administrador inicial criado.")


if __name__ == "__main__":
    main()
