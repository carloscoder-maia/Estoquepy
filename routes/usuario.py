from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.database import get_db
from core.dependencias import exigir_admin
from models.usuario import Usuario
from schemas.usuario import UsuarioResponse
from services.usuario import UsuarioService


router = APIRouter(prefix="/usuarios", tags=["Usuários"])


@router.get(
    "",
    response_model=list[UsuarioResponse],
    dependencies=[Depends(exigir_admin)],
)
def listar_usuarios(
    db: Annotated[Session, Depends(get_db)],
) -> list[Usuario]:
    return UsuarioService().listar(db)