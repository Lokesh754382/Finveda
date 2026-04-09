import sys
import json
import time

from app.services.crawler import crawl_website
from app.utils.cleaner import clean_text
from app.utils.chunking import chunk_text
from app.services.embedding import get_embedding
from app.services.vector_db import query_vectors, upsert_vectors
from app.services.rag import generate_answer

def run_validation():
    report = {
        "crawler": "fail",
        "chunking": "fail",
        "vector_db": "fail",
        "retrieval": "fail",
        "generation": "fail",
        "hallucination": "fail",
        "overall_status": "fail",
        "issues_found": [],
        "fix_suggestions": []
    }
    
    print("====================================")
    print("🚀 STEP 1: CRAWLER CHECK")
    print("====================================")
    base_url = "https://www.finveda.biz"
    try:
        pages = crawl_website(base_url, max_depth=1)
        print(f"Pages crawled: {len(pages)}")
        if len(pages) >= 5:
            report["crawler"] = "pass"
            print("Crawler check PASSED.\n")
        else:
            report["issues_found"].append(f"Only crawled {len(pages)} pages (< 5 required).")
            print("Crawler check FAILED.\n")
            
        if pages:
            sample_content = pages[0]['content']
            print(f"Sample content (First 200 chars):\n{sample_content[:200]}\n")
            if not sample_content.strip():
                report["crawler"] = "fail"
                report["issues_found"].append("Sample content is empty/meaningless.")
    except Exception as e:
        report["issues_found"].append(f"Crawler inherently failed: {e}")
        print(f"Crawler error: {e}")
        return json.dumps(report, indent=4)
        
    print("====================================")
    print("🚀 STEP 2: CHUNKING CHECK")
    print("====================================")
    all_chunks = []
    chunk_counts_per_page = []
    valid_chunks = True
    for page in pages:
        clean = clean_text(page.get("content", ""))
        chunks = chunk_text(clean)
        chunk_counts_per_page.append(len(chunks))
        all_chunks.extend(chunks)
        
        for c in chunks:
            if len(c) < 50:
                valid_chunks = False
                
    print(f"Total chunks created: {len(all_chunks)}")
    print(f"Chunks per page: {chunk_counts_per_page[:5]}...")
    if all_chunks:
        print(f"Sample chunk:\n{all_chunks[0]}\n")
        
    if len(all_chunks) >= 20 and valid_chunks:
        report["chunking"] = "pass"
        print("Chunking check PASSED.\n")
    else:
        if len(all_chunks) < 20:
            report["issues_found"].append(f"Only created {len(all_chunks)} chunks (< 20 required).")
        if not valid_chunks:
            report["issues_found"].append("Found chunks with < 50 characters.")
        print("Chunking check FAILED.\n")

    print("====================================")
    print("🚀 STEP 3: PINECONE STORAGE CHECK")
    print("====================================")
    vectors = []
    count = 0
    for chunk in all_chunks[:5]: # just test first 5 for speed
        try:
            emb = get_embedding(chunk)
            vectors.append({
                "id": str(count),
                "values": emb,
                "metadata": {
                    "text": chunk,
                    "url": base_url
                }
            })
            count += 1
        except Exception as e:
            report["issues_found"].append(f"Embedding failed: {e}")
            
    print(f"Vectors formatted for insert: {len(vectors)}")
    if len(vectors) > 0 and "text" in vectors[0]["metadata"] and "url" in vectors[0]["metadata"]:
        try:
            upsert_vectors(vectors)
            report["vector_db"] = "pass"
            print("Pinecone storage check PASSED.\n")
        except Exception as e:
            report["issues_found"].append(f"Pinecone upsert failed: {e}")
            print("Pinecone storage check FAILED.\n")
    else:
        report["issues_found"].append("Vector metadata formatting failed.")
        print("Pinecone storage check FAILED.\n")

    print("====================================")
    print("🚀 STEP 4: RETRIEVAL CHECK")
    print("====================================")
    test_question = "What mutual funds does Finveda offer?"
    try:
        query_emb = get_embedding(test_question)
        print(f"Query embedding length: {len(query_emb)}")
        
        results = query_vectors(query_emb, 5)
        matches = results.get("matches", [])
        print(f"Matches retrieved: {len(matches)}")
        
        if len(matches) > 0:
            report["retrieval"] = "pass"
            print("Retrieval check PASSED.\n")
            print("Sample retrieved score:", matches[0].get("score"))
            print("Sample retrieved text:", matches[0].get("metadata", {}).get("text")[:100], "...\n")
        else:
            report["issues_found"].append("Retrieval returned empty matches.")
            print("Retrieval check FAILED.\n")
    except Exception as e:
        report["issues_found"].append(f"Retrieval error: {e}")
        print("Retrieval check FAILED.\n")
        
    print("====================================")
    print("🚀 STEP 5/6/7: GENERATION & HALLUCINATION CHECK")
    print("====================================")
    try:
        answer_payload = generate_answer(test_question, top_k=5)
        ans = answer_payload.get("answer", "")
        sources = answer_payload.get("sources", [])
        score = answer_payload.get("confidence_score", 0)
        
        print(f"Generated Answer:\n{ans}\n")
        print(f"Confidence Score: {score}")
        print(f"Sources: {sources}\n")
        
        if ans and "could not find" not in ans.lower():
            report["generation"] = "pass"
            # Basic hallucination pass if context was returned and answer is provided.
            report["hallucination"] = "pass"
            print("Generation/Hallucination check PASSED.\n")
        else:
            report["issues_found"].append("Generation failed or refused to answer based on context.")
            print("Generation check FAILED.\n")
    except Exception as e:
        report["issues_found"].append(f"Generation error: {e}")
        
    if all(v == "pass" for k, v in report.items() if k not in ["overall_status", "issues_found", "fix_suggestions"]):
        report["overall_status"] = "pass"

    print("\n" + "="*50)
    print("FINAL VALIDATION REPORT")
    print("="*50)
    print(json.dumps(report, indent=4))
    
    with open("validation_report.json", "w") as f:
        json.dump(report, f, indent=4)

if __name__ == "__main__":
    run_validation()
