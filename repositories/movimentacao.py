from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.movimentacao import Movimentacao
from schemas.movimentacao import MovimentacaoCreate


class MovimentacaoRepository:

    # Registrar movimentação
    def criar(
        self,
        db: Session,
        dados: MovimentacaoCreate,
        usuario_id: int
    ):
        movimentacao = Movimentacao(
            **dados.model_dump(),
            usuario_id=usuario_id
        )

        db.add(movimentacao)
        db.flush()
        db.refresh(movimentacao)

        return movimentacao

    # Listar movimentações
    def listar(self, db: Session):
        consulta = select(Movimentacao).order_by(
            Movimentacao.data_movimentacao.desc(),
            Movimentacao.id.desc()
        )

        return db.scalars(consulta).all()

    # Buscar movimentação por ID
    def buscar_por_id(
        self, db: Session, movimentacao_id: int
    ):
        return db.get(Movimentacao, movimentacao_id)

    # Buscar movimentações por produto
    def buscar_por_produto(
        self, db: Session, produto_id: int
    ):
        consulta = select(Movimentacao).where(
            Movimentacao.produto_id == produto_id
        ).order_by(Movimentacao.id.desc())

        return db.scalars(consulta).all()

    # Buscar movimentações por usuário
    def buscar_por_usuario(
        self, db: Session, usuario_id: int
    ):
        consulta = select(Movimentacao).where(
            Movimentacao.usuario_id == usuario_id
        ).order_by(Movimentacao.id.desc())

        return db.scalars(consulta).all()

    # Buscar movimentações por tipo
    def buscar_por_tipo(
        self, db: Session, tipo: str
    ):
        consulta = select(Movimentacao).where(
            Movimentacao.tipo == tipo
        ).order_by(Movimentacao.id.desc())

        return db.scalars(consulta).all()

    # Buscar movimentações por período
    def buscar_por_periodo(
        self,
        db: Session,
        data_inicio: datetime,
        data_fim: datetime
    ):
        consulta = select(Movimentacao).where(
            Movimentacao.data_movimentacao >= data_inicio,
            Movimentacao.data_movimentacao < data_fim
        ).order_by(
            Movimentacao.data_movimentacao.desc(),
            Movimentacao.id.desc()
        )

        return db.scalars(consulta).all()