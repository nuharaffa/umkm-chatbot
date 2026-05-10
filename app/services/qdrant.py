import os
from google import genai
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

COLLECTION_NAME = "chatbot_docs"
VECTOR_SIZE = 3072
SCORE_THRESHOLD = 0.65
SEARCH_LIMIT = 4
EMBED_MODEL = "gemini-embedding-001"

_qdrant_client: QdrantClient | None = None
_gemini_client: genai.Client | None = None


def get_qdrant_client() -> QdrantClient:
    global _qdrant_client
    if _qdrant_client is None:
        _qdrant_client = QdrantClient(
            url=os.environ["QDRANT_URL"],
            api_key=os.environ["QDRANT_KEY"],
        )
    return _qdrant_client


def get_gemini_client() -> genai.Client:
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = genai.Client(api_key=os.environ["GEMINI_KEY"])
    return _gemini_client


def embed_query(text: str) -> list[float]:
    client = get_gemini_client()
    result = client.models.embed_content(
        model=EMBED_MODEL,
        contents=text,
    )
    return result.embeddings[0].values


def search_context(query: str) -> list[dict]:
    try:
        vector = embed_query(query)
        client = get_qdrant_client()
    except Exception as e:
        print(f"[RAG] Search failed: {e}")
        return []

    try:
        hits = client.query_points(
            collection_name=COLLECTION_NAME,
            query=vector,
            limit=SEARCH_LIMIT,
            score_threshold=SCORE_THRESHOLD,
            with_payload=True,
        )
        return [
            {
                "text": point.payload["text"],
                "source": point.payload["source"],
                "chunk_id": point.payload["chunk_id"],
            }
            for point in hits.points
        ]
    except Exception as e:
        print(f"[RAG] Parse results failed: {e}")
        return []
