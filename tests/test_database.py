from sqlalchemy import text, inspect


# Testar conexão com o banco
def test_conexao_banco(db):
    resultado = db.execute(
        text("SELECT 1")
    ).scalar_one()

    assert resultado == 1


# Testar isolamento do banco
def test_banco_de_testes(db):
    resultado = db.execute(
        text("SELECT current_database()")
    ).scalar_one()

    assert resultado == "stockpy_test"


# Testar existência das tabelas
def test_tabelas_banco(db):
    inspetor = inspect(db.connection())

    tabelas = set(inspetor.get_table_names())

    tabelas_esperadas = {
        "alembic_version",
        "categorias",
        "fornecedores",
        "produtos",
        "usuarios",
        "movimentacoes"
    }

    assert tabelas_esperadas.issubset(tabelas)