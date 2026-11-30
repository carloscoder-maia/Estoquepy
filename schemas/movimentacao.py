from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


# Campos básicos da movimentação
class MovimentacaoBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    produto_id: int = Field(gt=0)
    tipo: Literal["entrada", "saida"]
    quantidade: int = Field(gt=0)
    observacao: str | None = None


# Registro de movimentação
class MovimentacaoCreate(MovimentacaoBase):
    pass


# Resposta da API
class MovimentacaoResponse(MovimentacaoBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    data_movimentacao: datetime