from logging.config import fileConfig

from alembic import context
from sqlalchemy import text

from core.database import Base, engine
import models

# Configuração do Alembic
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Selecionar banco de dados
argumentos = context.get_x_argument(as_dictionary=True)
ambiente = argumentos.get("ambiente", "principal")

if ambiente == "teste":
    from tests.database import test_engine

    migration_engine = test_engine
    banco_esperado = "stockpy_test"

elif ambiente == "principal":
    migration_engine = engine
    banco_esperado = "stockpy"

else:
    raise RuntimeError("Ambiente de migração inválido.")

# Proteger o banco de dados
if migration_engine.url.database != banco_esperado:
    raise RuntimeError("Banco de dados incorreto.")

# Metadados dos modelos
target_metadata = Base.metadata

# Migrações offline
def run_migrations_offline():
    context.configure(
        url=migration_engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True
    )

    with context.begin_transaction():
        context.run_migrations()

# Migrações online
def run_migrations_online():
    with migration_engine.connect() as connection:

        banco_atual = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

        if banco_atual != banco_esperado:
            raise RuntimeError("Banco conectado incorretamente.")

        connection.rollback()

        print(f"Banco de migração: {banco_atual}")

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True
        )

        with context.begin_transaction():
            context.run_migrations()

# Executar migrações
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()