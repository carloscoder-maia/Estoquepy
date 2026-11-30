from pydantic import BaseModel, Field, ConfigDict


# Campos básicos da categoria
class CategoriaBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=1, max_length=100)
    descricao: str | None = None


# Cadastro de categoria
class CategoriaCreate(CategoriaBase):
    pass


# Atualização de categoria
class CategoriaUpdate(CategoriaBase):
    pass


# Resposta da API
class CategoriaResponse(CategoriaBase):
    model_config = ConfigDict(from_attributes=True)

    id: int