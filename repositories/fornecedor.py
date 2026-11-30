from sqlalchemy import select
from sqlalchemy.orm import Session

from models.fornecedor import Fornecedor
from schemas.fornecedor import FornecedorCreate, FornecedorUpdate


class FornecedorRepository:

    # Cadastrar fornecedor
    def criar(self, db: Session, dados: FornecedorCreate):
        fornecedor = Fornecedor(**dados.model_dump())

        db.add(fornecedor)
        db.flush()
        db.refresh(fornecedor)

        return fornecedor

    # Listar fornecedores
    def listar(self, db: Session):
        consulta = select(Fornecedor).order_by(Fornecedor.id)

        return db.scalars(consulta).all()

    # Buscar fornecedor por ID
    def buscar_por_id(self, db: Session, fornecedor_id: int):
        return db.get(Fornecedor, fornecedor_id)

    # Buscar fornecedor por CNPJ
    def buscar_por_cnpj(self, db: Session, cnpj: str):
        consulta = select(Fornecedor).where(
            Fornecedor.cnpj == cnpj
        )

        return db.scalars(consulta).first()

    # Buscar fornecedores por nome
    def buscar_por_nome(self, db: Session, nome: str):
        consulta = select(Fornecedor).where(
            Fornecedor.nome.ilike(f"%{nome}%")
        ).order_by(Fornecedor.id)

        return db.scalars(consulta).all()

    # Atualizar fornecedor
    def atualizar(
        self,
        db: Session,
        fornecedor: Fornecedor,
        dados: FornecedorUpdate
    ):
        for campo, valor in dados.model_dump(
            exclude_unset=True
        ).items():
            setattr(fornecedor, campo, valor)

        db.flush()
        db.refresh(fornecedor)

        return fornecedor

    # Excluir fornecedor
    def excluir(self, db: Session, fornecedor: Fornecedor):
        db.delete(fornecedor)
        db.flush()