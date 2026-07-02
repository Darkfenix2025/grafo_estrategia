import sys
from pathlib import Path

# Asegurar que el backend está en el path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from models.db import init_db
from routers import clients, cases, analysis, graph, hallazgos, presentaciones, chat

app = FastAPI(title="JurisGraph", description="Grafo de Conocimiento Judicial", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(clients.router)
app.include_router(cases.router)
app.include_router(analysis.router)
app.include_router(graph.router)
app.include_router(hallazgos.router)
app.include_router(presentaciones.router)
app.include_router(chat.router)


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def root():
    return {"name": "JurisGraph", "version": "1.0.0", "status": "running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
