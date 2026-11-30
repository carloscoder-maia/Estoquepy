from sqlalchemy import String, Boolean, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from core.database import Base

# Modelo de usuários
class Usuario(Base):
    __tablename__ = "usuarios"

    __table_args__ = (
        CheckConstraint(
            "permissao IN ('admin', 'operador')",
            name="ck_usuario_permissao"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    nome: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(150), unique=True, nullable=False
    )

    senha_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    permissao: Mapped[str] = mapped_column(
        String(20), default="operador"
    )

    ativo: Mapped[bool] = mapped_column(
        Boolean, default=True
    )