from collections.abc import Iterator
from contextlib import contextmanager

from pwdlib import PasswordHash
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.usuario import Usuario
from repositories.usuario import UsuarioRepository
from schemas.usuario import UsuarioCreate, UsuarioUpdate


class UsuarioDuplicadoError(ValueError):
    pass


class UsuarioNaoEncontradoError(LookupError):
    pass


class UsuarioService:
    def __init__(self) -> None:
        self.repository = UsuarioRepository()
        self.password_hash = PasswordHash.recommended()

    @contextmanager
    def _tratar_email_duplicado(self, db: Session) -> Iterator[None]:
        try:
            with db.begin_nested():
                yield
        except IntegrityError as erro:
            diagnostico = getattr(erro.orig, "diag", None)
            restricao = getattr(diagnostico, "constraint_name", None)

            if restricao == "usuarios_email_key":
                raise UsuarioDuplicadoError(
                    "Já existe um usuário com esse e-mail."
                ) from erro

            raise

    def criar(self, db: Session, dados: UsuarioCreate) -> Usuario:
        senha_hash = self.password_hash.hash(dados.senha.get_secret_value())

        with self._tratar_email_duplicado(db):
            return self.repository.criar(db, dados, senha_hash)

    def listar(self, db: Session) -> list[Usuario]:
        return list(self.repository.listar(db))

    def buscar_por_id(self, db: Session, usuario_id: int) -> Usuario:
        usuario = self.repository.buscar_por_id(db, usuario_id)

        if usuario is None:
            raise UsuarioNaoEncontradoError(
                f"Usuário com ID {usuario_id} não encontrado."
            )

        return usuario

    def buscar_por_email(self, db: Session, email: str) -> Usuario | None:
        return self.repository.buscar_por_email(db, email)

    def buscar_por_nome(self, db: Session, nome: str) -> list[Usuario]:
        return list(self.repository.buscar_por_nome(db, nome))

    def listar_ativos(self, db: Session) -> list[Usuario]:
        return list(self.repository.listar_ativos(db))

    def atualizar(
        self, db: Session, usuario_id: int, dados: UsuarioUpdate
    ) -> Usuario:
        usuario = self.buscar_por_id(db, usuario_id)

        with self._tratar_email_duplicado(db):
            return self.repository.atualizar(db, usuario, dados)

    def desativar(self, db: Session, usuario_id: int) -> Usuario:
        usuario = self.buscar_por_id(db, usuario_id)
        return self.repository.desativar(db, usuario)