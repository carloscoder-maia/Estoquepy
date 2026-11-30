from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


# Campos básicos do produto
class ProdutoBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=1, max_length=150)
    sku: str = Field(min_length=1, max_length=50)
    descricao: str | None = None
    preco: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    estoque_minimo: int = Field(default=0, ge=0)
    categoria_id: int = Field(gt=0)
    fornecedor_id: int = Field(gt=0)


# Cadastro de produto
class ProdutoCreate(ProdutoBase):
    pass


# Atualização de produto
class ProdutoUpdate(ProdutoBase):
    pass


# Resposta da API
class ProdutoResponse(ProdutoBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    quantidade: int = Field(ge=0)