from collections.abc import Iterator
from contextlib import contextmanager

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


@contextmanager
def gravar(
    db: Session, *, conflitos: dict[str, str] | None = None
) -> Iterator[None]:
    try:
        yield
        db.commit()
    except IntegrityError as erro:
        db.rollback()
        diagnostico = getattr(erro.orig, "diag", None)
        restricao = getattr(diagnostico, "constraint_name", None)
        mensagem = (conflitos or {}).get(restricao)
        if mensagem is not None:
            raise HTTPException(status_code=409, detail=mensagem) from erro
        raise
    except Exception:
        db.rollback()
        raise
