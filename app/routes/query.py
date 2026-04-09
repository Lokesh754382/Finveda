from fastapi import APIRouter
from app.services.rag import generate_answer

router = APIRouter()

@router.post("/query")
def query(data: dict):
    return generate_answer(data["question"], data.get("top_k", 5))