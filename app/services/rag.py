from app.services.embedding import get_embedding
from app.services.vector_db import query_vectors
from app.services.prompt import build_prompt
import openai


def keyword_score(text, query):
    query_words = query.lower().split()
    text_lower = text.lower()
    return sum(1 for w in query_words if w in text_lower)


def generate_answer(question, top_k=5):
    query_embedding = get_embedding(question)

    results = query_vectors(query_embedding, top_k=10)

    matches = results.get("matches", [])

    if not matches:
        return {
            "answer": "We could not find relevant information on the website regarding your query. Please contact Finveda support for further assistance.",
            "sources": [],
            "confidence_score": 0.3
        }

    ranked_matches = sorted(
        matches,
        key=lambda m: keyword_score(m["metadata"]["text"], question),
        reverse=True
    )

    top_matches = ranked_matches[:5]

    contexts = []
    sources = []

    for match in top_matches:
        contexts.append(match["metadata"]["text"])
        sources.append(match["metadata"]["url"])

    context_text = "\n\n".join(contexts)

    prompt = build_prompt(context_text, question)

    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Answer only using the provided context."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        max_tokens=200
    )

    confidence = min(len(matches) / 10, 1.0)

    return {
        "answer": response.choices[0].message.content,
        "sources": list(dict.fromkeys(sources)),
        "confidence_score": round(confidence, 2)
    }