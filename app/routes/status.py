from fastapi import APIRouter
from datetime import datetime

router = APIRouter()

@router.get("/status")
def status():
    return {
        "last_crawl_timestamp": datetime.utcnow(),
        "status": "ready"
    }