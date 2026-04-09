from fastapi import FastAPI
from app.routes import crawl, query, status

app = FastAPI(title="Finveda RAG Backend")

app.include_router(crawl.router)
app.include_router(query.router)
app.include_router(status.router)