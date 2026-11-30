from datetime import datetime
from sqlalchemy import (
    String, Text, ForeignKey,
    DateTime, CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.database import Base
from models.produto import Produto
from models.usuario import Usuario

# Modelo de movimentações de estoque
class Movimentacao(Base):
    __tablename__ = "movimentacoes"

    __table_args__ = (
        CheckConstraint(
            "quantidade > 0",
            name="ck_movimentacao_quantidade"
        ),
        CheckConstraint(
            "tipo IN ('entrada', 'saida')",
            name="ck_movimentacao_tipo"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    produto_id: Mapped[int] = mapped_column(
        ForeignKey("produtos.id"), nullable=False
    )

    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id"), nullable=False
    )

    tipo: Mapped[str] = mapped_column(
        String(10), nullable=False
    )

    quantidade: Mapped[int] = mapped_column(
        nullable=False
    )

    observacao: Mapped[str | None] = mapped_column(Text)

    data_movimentacao: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    produto: Mapped[Produto] = relationship()

    usuario: Mapped[Usuario] = relationship()