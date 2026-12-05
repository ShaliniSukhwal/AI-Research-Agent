
from backend.app.services.vector_service import collection, embedding_model
from backend.app.services.pii_service import mask_pii


def migrate_existing_pii():
    print("Starting PII migration...")

    data = collection.get(include=["documents", "metadatas"])

    ids = data["ids"]
    documents = data["documents"]

    updated_count = 0

    for chunk_id, original_text in zip(ids, documents):

        if not original_text:
            continue

        masked_text = mask_pii(original_text)
    
        if masked_text == original_text:
            continue

    
        # Generate a new embedding from the masked text.
        new_embedding = embedding_model.encode(
            masked_text
        ).tolist()

        # Preserve the existing chunk ID and metadata.
        collection.update(
            ids=[chunk_id],
            documents=[masked_text],
            embeddings=[new_embedding]
        )

        updated_count += 1

        print(f"Updated chunk: {chunk_id}")

    print("\nMigration completed!")
    print(f"Total chunks scanned: {len(ids)}")
    print(f"Chunks updated: {updated_count}")


if __name__ == "__main__":
    migrate_existing_pii()
