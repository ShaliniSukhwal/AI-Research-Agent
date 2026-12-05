
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


DB_PATH = Path("backend/chroma_data")
DB_PATH.mkdir(parents=True, exist_ok=True)

client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="research_documents"
)

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


def store_document(
    document_id: str,
    filename: str,
    chunks: list[str],
    file_hash: str
) -> int:
    if not chunks:
        return 0

    embeddings = embedding_model.encode(
        chunks,
        normalize_embeddings=True
    ).tolist()

    collection.add(
        ids=[
            f"{document_id}_chunk_{i}"
            for i in range(len(chunks))
        ],
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {
                "document_id": document_id,
                "filename": filename,
                "file_hash": file_hash,
                "chunk_index": i
            }
            for i in range(len(chunks))
    ]
    )

    return len(chunks)

def search_documents(query: str, top_k: int = 3) -> list[dict]:
    if not query.strip():
        return []

    count = collection.count()

    if count == 0:
        return []

    query_embedding = embedding_model.encode(
        [query],
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, count),
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    for text, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        matches.append({
            "text": text,
            "filename": metadata["filename"],
            "distance": distance
        })

    return matches

def list_documents() -> list[dict]:
    results = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"]:
        if not metadata:
            continue

        document_id = metadata["document_id"]

        if document_id not in documents:
            documents[document_id] = {
                "document_id": document_id,
                "filename": metadata["filename"]
            }

    return list(documents.values())


def document_hash_exists(file_hash: str) -> bool:
    results = collection.get(
        where={"file_hash": file_hash},
        limit=1
    )

    return len(results["ids"]) > 0

def delete_document_vectors(document_id: str) -> None:
    collection.delete(
        where={"document_id": document_id}
    )