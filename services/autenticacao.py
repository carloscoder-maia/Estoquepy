from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from models.usuario import Usuario
from schemas.usuario import UsuarioLogin
from services.usuario import UsuarioService


_verificador = PasswordHash.recommended()
_hash_ficticio = _verificador.hash("Valor fictício para verificação de login")


class CredenciaisInvalidasError(ValueError):
    pass


class AutenticacaoService:
    def __init__(self) -> None:
        self.usuario_service = UsuarioService()

    def autenticar(self, db: Session, dados: UsuarioLogin) -> Usuario:
        usuario = self.usuario_service.buscar_por_email(db, dados.email)
        senha_hash = usuario.senha_hash if usuario is not None else _hash_ficticio

        senha_valida = _verificador.verify(
            dados.senha.get_secret_value(), senha_hash
        )

        if usuario is None or not senha_valida or not usuario.ativo:
            raise CredenciaisInvalidasError("E-mail ou senha inválidos.")

        return usuario