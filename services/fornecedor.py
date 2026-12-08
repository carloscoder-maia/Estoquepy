from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.fornecedor import Fornecedor
from repositories.fornecedor import FornecedorRepository
from schemas.fornecedor import FornecedorCreate, FornecedorUpdate


class FornecedorDuplicadoError(ValueError):
    pass


class FornecedorNaoEncontradoError(LookupError):
    pass


class FornecedorService:
    def __init__(self) -> None:
        self.repository = FornecedorRepository()

    @contextmanager
    def _tratar_cnpj_duplicado(self, db: Session) -> Iterator[None]:
        try:
            with db.begin_nested():
                yield
        except IntegrityError as erro:
            diagnostico = getattr(erro.orig, "diag", None)
            restricao = getattr(diagnostico, "constraint_name", None)

            if restricao == "fornecedores_cnpj_key":
                raise FornecedorDuplicadoError(
                    "Já existe um fornecedor com esse CNPJ."
                ) from erro

            raise

    def criar(self, db: Session, dados: FornecedorCreate) -> Fornecedor:
        with self._tratar_cnpj_duplicado(db):
            fornecedor = self.repository.criar(db, dados)

        return fornecedor

    def listar(self, db: Session) -> list[Fornecedor]:
        return list(self.repository.listar(db))

    def buscar_por_id(self, db: Session, fornecedor_id: int) -> Fornecedor:
        fornecedor = self.repository.buscar_por_id(db, fornecedor_id)

        if fornecedor is None:
            raise FornecedorNaoEncontradoError(
                f"Fornecedor com ID {fornecedor_id} não encontrado."
            )

        return fornecedor

    def buscar_por_nome(self, db: Session, nome: str) -> list[Fornecedor]:
        return list(self.repository.buscar_por_nome(db, nome))

    def atualizar(
        self, db: Session, fornecedor_id: int, dados: FornecedorUpdate
    ) -> Fornecedor:
        fornecedor = self.buscar_por_id(db, fornecedor_id)

        with self._tratar_cnpj_duplicado(db):
            atualizado = self.repository.atualizar(db, fornecedor, dados)

        return atualizado

    def excluir(self, db: Session, fornecedor_id: int) -> None:
        fornecedor = self.buscar_por_id(db, fornecedor_id)
        self.repository.excluir(db, fornecedor)