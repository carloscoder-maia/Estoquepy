import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

load_dotenv()

# Carregar conexão de testes
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL não configurada.")

# Proteger o banco principal
url = make_url(TEST_DATABASE_URL)

if url.database != "stockpy_test":
    raise RuntimeError("Banco de dados de testes inválido.")

# Configurar conexão
test_engine = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)

# Testar conexão
if __name__ == "__main__":
    with test_engine.connect() as conexao:
        resultado = conexao.execute(
            text("SELECT current_database()")
        ).scalar_one()

        print(f"Banco conectado: {resultado}")

        if resultado != "stockpy_test":
            raise RuntimeError("Banco incorreto.")

        print("Conexão de testes realizada com sucesso!")