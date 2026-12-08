import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Carregar variáveis de ambiente
load_dotenv()

# Configuração da conexão
def configurar_url() -> URL:
    url_externa = os.getenv("DATABASE_URL")
    if url_externa:
        url = make_url(url_externa)
        if url.drivername in {"postgres", "postgresql", "postgresql+psycopg"}:
            return url.set(drivername="postgresql+psycopg")
        raise ValueError("DATABASE_URL deve usar PostgreSQL.")

    return URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME"),
    )


DATABASE_URL = configurar_url()


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

# Gerenciamento de sessões
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False
)

# Classe base dos modelos
class Base(DeclarativeBase):
    pass

# Disponibilizar sessão do banco
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

# Testar conexão
if __name__ == "__main__":
    with engine.connect() as conexao:
        conexao.execute(text("SELECT 1"))
        print("Conexão com PostgreSQL realizada com sucesso!")