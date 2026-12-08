from sqlalchemy.orm import Session

from schemas.categoria import CategoriaCreate, CategoriaUpdate
from models.categoria import Categoria
from repositories.categoria import CategoriaRepository
from schemas.categoria import CategoriaCreate


class CategoriaDuplicadaError(ValueError):
    pass

class CategoriaNaoEncontradaError(LookupError):
    pass

class CategoriaService:
    def __init__(self) -> None:
        self.repository = CategoriaRepository()

    def criar(self, db: Session, dados: CategoriaCreate) -> Categoria:
        if self.repository.buscar_por_nome(db, dados.nome) is not None:
            raise CategoriaDuplicadaError("Já existe uma categoria com esse nome.")

        return self.repository.criar(db, dados)

    def listar(self, db: Session) -> list[Categoria]:
        return list(self.repository.listar(db))

    def buscar_por_id(self, db: Session, categoria_id: int) -> Categoria:
        categoria = self.repository.buscar_por_id(db, categoria_id)

        if categoria is None:
            raise CategoriaNaoEncontradaError(
                f"Categoria com ID {categoria_id} não encontrada."
            )

        return categoria

    def atualizar(
        self, db: Session, categoria_id: int, dados: CategoriaUpdate
    ) -> Categoria:
        categoria = self.buscar_por_id(db, categoria_id)

        if dados.nome != categoria.nome:
            existente = self.repository.buscar_por_nome(db, dados.nome)
            if existente is not None:
                raise CategoriaDuplicadaError(
                    "Já existe uma categoria com esse nome."
                )

        return self.repository.atualizar(db, categoria, dados)

    def excluir(self, db: Session, categoria_id: int) -> None:
        categoria = self.buscar_por_id(db, categoria_id)
        self.repository.excluir(db, categoria)