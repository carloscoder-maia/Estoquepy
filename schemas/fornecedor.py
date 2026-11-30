from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator
import re


# Campos básicos do fornecedor
class FornecedorBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=1, max_length=150)
    cnpj: str
    email: EmailStr | None = Field(default=None, max_length=150)
    telefone: str | None = Field(default=None, max_length=20)
    endereco: str | None = Field(default=None, max_length=255)

    # Validar formato do CNPJ
    @field_validator("cnpj")
    @classmethod
    def validar_cnpj(cls, valor: str) -> str:
        if not re.fullmatch(r"[0-9./-]+", valor):
            raise ValueError("CNPJ contém caracteres inválidos")

        cnpj = re.sub(r"[./-]", "", valor)

        if len(cnpj) != 14:
            raise ValueError("O CNPJ deve possuir 14 dígitos")

        return cnpj


# Cadastro de fornecedor
class FornecedorCreate(FornecedorBase):
    pass


# Atualização de fornecedor
class FornecedorUpdate(FornecedorBase):
    pass


# Resposta da API
class FornecedorResponse(FornecedorBase):
    model_config = ConfigDict(from_attributes=True)

    id: int