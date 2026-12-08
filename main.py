from fastapi import FastAPI

from routes.autenticacao import router as autenticacao_router
from routes.categoria import router as categoria_router
from routes.fornecedor import router as fornecedor_router
from routes.movimentacao import router as movimentacao_router
from routes.produto import router as produto_router
from routes.usuario import router as usuario_router


app = FastAPI(
    title="StockPy API",
    description="API REST para gerenciamento de estoque.",
    version="1.0.0",
)

app.include_router(autenticacao_router)
app.include_router(usuario_router)
app.include_router(categoria_router)
app.include_router(fornecedor_router)
app.include_router(produto_router)
app.include_router(movimentacao_router)


@app.get("/")
def home():
    return {"message": "StockPy API", "status": "online"}
