from fastapi import FastAPI

from routes.autenticacao import router as autenticacao_router
from routes.usuario import router as usuario_router


app = FastAPI(
    title="StockPy API",
    description="API REST para gerenciamento de estoque.",
    version="1.0.0",
)

app.include_router(autenticacao_router)
app.include_router(usuario_router)


@app.get("/")
def home():
    return {
        "message": "StockPy API",
        "status": "online",
    }