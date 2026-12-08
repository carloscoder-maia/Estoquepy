# EstoquePy

API REST de gerenciamento de estoque com FastAPI, PostgreSQL, SQLAlchemy e Alembic. O Swagger permite demonstrar o fluxo completo pelo navegador.

## Executar no Windows

1. Instale o Python e o PostgreSQL. Crie um banco vazio chamado `stockpy` e um usuário PostgreSQL com permissão para criar tabelas nele.
2. Na raiz do repositório, prepare o ambiente:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

3. Edite o `.env` com os dados do PostgreSQL. Gere uma chave com `python -c "from secrets import token_hex; print(token_hex(32))"` e guarde o valor em `JWT_SECRET_KEY` no arquivo local.
4. Migre o banco, crie o primeiro administrador e inicie a API:

   ```powershell
   python -m alembic upgrade head
   python -m core.criar_admin
   python -m uvicorn main:app
   ```

Abra o [Swagger](http://127.0.0.1:8000/docs).

## Demonstrar o fluxo de estoque

1. Use `POST /auth/login` com o e-mail e a senha do administrador. Copie o valor de `access_token`, clique em **Authorize** no Swagger e cole apenas o token.
2. Cadastre um operador em `POST /usuarios`, uma categoria em `POST /categorias` e um fornecedor em `POST /fornecedores`.
3. Cadastre um produto em `POST /produtos` usando os IDs da categoria e do fornecedor. O saldo inicial é zero.
4. Como administrador ou operador, registre uma entrada de 10 e uma saída de 4 em `POST /movimentacoes`. Use `tipo` igual a `entrada` ou `saida`.
5. Confira o saldo de 6 em `GET /produtos/{produto_id}`. Uma tentativa de retirar 7 recebe HTTP 409 e preserva o saldo.
6. Consulte `GET /movimentacoes?produto_id=ID` e `GET /produtos/estoque-baixo`. O filtro de período do histórico usa `inicio` e `fim` com fuso horário e exclui o instante final.

Administradores gerenciam cadastros e desativam operadores. Usuários ativos consultam o estoque e registram movimentações. Cada movimentação guarda o ID da conta autenticada.

## Rodar os testes

Crie um banco PostgreSQL separado chamado `stockpy_test`. Preencha `TEST_DATABASE_URL` no `.env` com a URL desse banco usando o driver `postgresql+psycopg`. A fixture de integração verifica o nome do banco e reverte os dados de cada teste.

```powershell
python -m alembic -x ambiente=teste upgrade head
python -m pytest -q
```

## Deploy de demonstração no Render

O arquivo `render.yaml` define um Blueprint com um serviço Python e um
PostgreSQL de demonstração gratuitos na mesma região. O banco gratuito expira
após 30 dias. Use esse ambiente para dados fictícios.

No Render, crie um Blueprint vinculado à branch `main` deste repositório. Na
configuração inicial, informe `ADMIN_EMAIL` e `ADMIN_PASSWORD` como valores
privados. O Render gera a chave JWT e injeta a URL interna do banco. O serviço
aplica as migrações e cria o primeiro administrador antes de iniciar. Após
confirmar o login, remova as duas variáveis de inicialização do administrador.

O endereço criado pelo Render oferece `/docs` e `/health`. O GitHub Actions
roda as migrações e a suíte em um PostgreSQL isolado. Depois que o Blueprint
estiver conectado, pushes na `main` disparam o deploy após a aprovação dos
checks de CI.
