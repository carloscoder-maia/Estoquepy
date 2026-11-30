from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from core.database import Base

# Modelo de fornecedores
class Fornecedor(Base):
    __tablename__ = "fornecedores"

    id: Mapped[int] = mapped_column(primary_key=True)

    nome: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    cnpj: Mapped[str] = mapped_column(
        String(14), unique=True, nullable=False
    )

    email: Mapped[str | None] = mapped_column(String(150))

    telefone: Mapped[str | None] = mapped_column(String(20))

    endereco: Mapped[str | None] = mapped_column(String(255))