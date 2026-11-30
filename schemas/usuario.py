from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, EmailStr, SecretStr


# Campos básicos do usuário
class UsuarioBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=1, max_length=150)
    email: EmailStr = Field(max_length=150)


# Cadastro de usuário
class UsuarioCreate(UsuarioBase):
    senha: SecretStr = Field(min_length=8, max_length=128)


# Atualização de usuário
class UsuarioUpdate(UsuarioBase):
    pass


# Gerenciamento de permissões
class UsuarioPermissaoUpdate(BaseModel):
    permissao: Literal["admin", "operador"]
    ativo: bool


# Login de usuário
class UsuarioLogin(BaseModel):
    email: EmailStr
    senha: SecretStr


# Resposta da API
class UsuarioResponse(UsuarioBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    permissao: Literal["admin", "operador"]
    ativo: bool