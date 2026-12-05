
import hashlib
from pathlib import Path

from backend.app.services.vector_service import collection

UPLOAD_DIR = Path("backend/uploads")
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".csv", ".xlsx"}


def backfill_document_hashes():
    results = collection.get(include=["metadatas"])

    grouped = {}

    for chunk_id, metadata in zip(
        results["ids"], results["metadatas"]
    ):
        if not metadata:
            continue

        document_id = metadata.get("document_id")
        if not document_id:
            continue

        grouped.setdefault(document_id, []).append(
            (chunk_id, metadata)
        )

    updated = 0
    skipped = 0

    for document_id, chunks in grouped.items():
        if all(meta.get("file_hash") for _, meta in chunks):
            skipped += 1
            continue

        matching_files = [
            path for path in UPLOAD_DIR.glob(f"{document_id}.*")
            if path.suffix.lower() in ALLOWED_EXTENSIONS
        ]

        if len(matching_files) != 1:
            print(f"SKIPPED: {document_id} - original file missing or ambiguous")
            skipped += 1
            continue

        file_hash = hashlib.sha256(
            matching_files[0].read_bytes()
        ).hexdigest()

        ids = [chunk_id for chunk_id, _ in chunks]
        metadatas = [
            {**meta, "file_hash": file_hash}
            for _, meta in chunks
        ]

        collection.update(
            ids=ids,
            metadatas=metadatas
        )

        updated += 1
        print(f"UPDATED: {matching_files[0].name}")

    print(f"\nCompleted: {updated} updated, {skipped} skipped")


if __name__ == "__main__":
    backfill_document_hashes()
