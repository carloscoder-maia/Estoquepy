import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session


# Configurar sessão de testes
@pytest.fixture
def db():
    from tests.database import test_engine

    with test_engine.connect() as conexao:
        banco_atual = conexao.execute(
            text("SELECT current_database()")
        ).scalar_one()

        if banco_atual != "stockpy_test":
            raise RuntimeError("Banco de testes incorreto.")

        conexao.rollback()
        transacao = conexao.begin()

        sessao = Session(
            bind=conexao,
            autoflush=False,
            join_transaction_mode="create_savepoint"
        )

        try:
            yield sessao

        finally:
            sessao.close()

            if transacao.is_active:
                transacao.rollback()