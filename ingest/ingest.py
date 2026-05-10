import os
from dotenv import load_dotenv
load_dotenv()
from google import genai
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, Distance, VectorParams

COLLECTION_NAME = "chatbot_docs"
VECTOR_SIZE = 3072
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
EMBED_MODEL = "gemini-embedding-001"

DOCS_DIR = os.path.join(os.path.dirname(__file__), "docs")


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        if end < len(text):
            cut = text.rfind("\n", start, end)
            if cut == -1:
                cut = text.rfind(" ", start, end)
            if cut != -1:
                end = cut
        chunks.append(text[start:end].strip())
        start = end - overlap
    return [c for c in chunks if c]


def main():
    qdrant = QdrantClient(
        url=os.environ["QDRANT_URL"],
        api_key=os.environ["QDRANT_KEY"],
    )

    existing = [c.name for c in qdrant.get_collections().collections]
    if COLLECTION_NAME in existing:
        qdrant.delete_collection(COLLECTION_NAME)
        print(f"Collection '{COLLECTION_NAME}' deleted.")

    qdrant.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )
    print(f"Collection '{COLLECTION_NAME}' created (size={VECTOR_SIZE}).\n")

    gemini_client = genai.Client(api_key=os.environ["GEMINI_KEY"])

    doc_files = [f for f in os.listdir(DOCS_DIR) if f.endswith(".txt")]
    point_id = 0

    for doc_file in sorted(doc_files):
        source_name = doc_file.replace(".txt", "")
        with open(os.path.join(DOCS_DIR, doc_file), "r", encoding="utf-8") as f:
            text = f.read()

        chunks = chunk_text(text)
        print(f"  {doc_file}: {len(chunks)} chunks")

        for i, chunk in enumerate(chunks):
            result = gemini_client.models.embed_content(
                model=EMBED_MODEL,
                contents=chunk,
            )
            vector = result.embeddings[0].values

            qdrant.upsert(
                collection_name=COLLECTION_NAME,
                points=[
                    PointStruct(
                        id=point_id,
                        vector=vector,
                        payload={
                            "text": chunk,
                            "source": source_name,
                            "chunk_id": i,
                        },
                    )
                ],
            )
            point_id += 1
            print(f"  chunk {i+1}/{len(chunks)} done")

    print(f"\nDone! Total {point_id} vectors ingested to '{COLLECTION_NAME}'.")


if __name__ == "__main__":
    main()
