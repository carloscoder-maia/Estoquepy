from fastapi import FastAPI

# Configuração da aplicação
app = FastAPI(
    title="StockPy API",
    description="API REST para gerenciamento de estoque.",
    version="1.0.0"
)

# Verificar disponibilidade da API
@app.get("/")
def home():
    return {
        "message": "StockPy API",
        "status": "online"
    }