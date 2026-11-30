from decimal import Decimal
from sqlalchemy import String, Text, Numeric, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.database import Base
from models.categoria import Categoria
from models.fornecedor import Fornecedor

# Modelo de produtos
class Produto(Base):
    __tablename__ = "produtos"

    __table_args__ = (
        CheckConstraint("preco >= 0", name="ck_produto_preco"),
        CheckConstraint("quantidade >= 0", name="ck_produto_quantidade"),
        CheckConstraint("estoque_minimo >= 0", name="ck_produto_estoque_minimo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    nome: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    sku: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False
    )

    descricao: Mapped[str | None] = mapped_column(Text)

    preco: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    quantidade: Mapped[int] = mapped_column(
        default=0, nullable=False
    )

    estoque_minimo: Mapped[int] = mapped_column(
        default=0, nullable=False
    )

    categoria_id: Mapped[int] = mapped_column(
        ForeignKey("categorias.id"), nullable=False
    )

    fornecedor_id: Mapped[int] = mapped_column(
        ForeignKey("fornecedores.id"), nullable=False
    )

    categoria: Mapped[Categoria] = relationship()

    fornecedor: Mapped[Fornecedor] = relationship()