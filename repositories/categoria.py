from sqlalchemy import select
from sqlalchemy.orm import Session

from models.categoria import Categoria
from schemas.categoria import CategoriaCreate, CategoriaUpdate


class CategoriaRepository:

    # Cadastrar categoria
    def criar(self, db: Session, dados: CategoriaCreate):
        categoria = Categoria(**dados.model_dump())

        db.add(categoria)
        db.flush()
        db.refresh(categoria)

        return categoria

    # Listar categorias
    def listar(self, db: Session):
        consulta = select(Categoria).order_by(Categoria.id)

        return db.scalars(consulta).all()

    # Buscar categoria por ID
    def buscar_por_id(self, db: Session, categoria_id: int):
        return db.get(Categoria, categoria_id)

    # Buscar categoria por nome
    def buscar_por_nome(self, db: Session, nome: str):
        consulta = select(Categoria).where(
            Categoria.nome == nome
        )

        return db.scalars(consulta).first()

    # Atualizar categoria
    def atualizar(
        self,
        db: Session,
        categoria: Categoria,
        dados: CategoriaUpdate
    ):
        for campo, valor in dados.model_dump(
            exclude_unset=True
        ).items():
            setattr(categoria, campo, valor)

        db.flush()
        db.refresh(categoria)

        return categoria

    # Excluir categoria
    def excluir(self, db: Session, categoria: Categoria):
        db.delete(categoria)
        db.flush()