from fastapi import APIRouter, HTTPException
from app.services.crawler import crawl_website
from app.utils.chunking import chunk_text
from app.utils.cleaner import clean_text
from app.services.embedding import get_embedding
from app.services.vector_db import upsert_vectors
import time

router = APIRouter()


@router.post("/crawl")
async def crawl(data: dict):
    try:
        if "base_url" not in data:
            raise HTTPException(status_code=400, detail="base_url is required")

        start = time.time()

        pages = crawl_website(data["base_url"], data.get("max_depth", 2))

        if not pages:
            return {
                "status": "failed",
                "pages_crawled": 0,
                "chunks_created": 0,
                "message": "No pages crawled"
            }

        vectors = []
        count = 0
        failed = 0

        for page in pages:
            clean = clean_text(page.get("content", ""))
            chunks = chunk_text(clean)

            for chunk in chunks:
                try:
                    embedding = get_embedding(chunk)

                    vectors.append({
                        "id": str(count),
                        "values": embedding,
                        "metadata": {
                            "text": chunk,
                            "url": page.get("url", "")
                        }
                    })

                    count += 1

                except Exception as e:
                    print("Embedding error:", e)
                    failed += 1

        if not vectors:
            return {
                "status": "failed",
                "pages_crawled": len(pages),
                "chunks_created": 0,
                "message": "No vectors created"
            }

        # ✅ batch upsert
        batch_size = 100
        for i in range(0, len(vectors), batch_size):
            upsert_vectors(vectors[i:i + batch_size])

        return {
            "status": "completed",
            "pages_crawled": len(pages),
            "chunks_created": count,
            "failed_chunks": failed,
            "ingestion_time_seconds": round(time.time() - start, 2)
        }

    except Exception as e:
        return {
            "status": "failed",
            "error": str(e)
        }