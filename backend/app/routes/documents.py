
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from backend.app.core.dependencies import require_admin
from backend.app.models.user import User
from backend.app.services.document_service import extract_text
from backend.app.services.document_service import split_text
from backend.app.services.vector_service import store_document
from pydantic import BaseModel, Field
from backend.app.services.vector_service import search_documents
from backend.app.services.rag_service import generate_rag_answer
from backend.app.services.vector_service import list_documents
import hashlib
from backend.app.services.vector_service import document_hash_exists
from uuid import UUID
from backend.app.services.vector_service import delete_document_vectors
from backend.app.services.pii_service import mask_pii


router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = Path("backend/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".csv", ".xlsx"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    admin: User = Depends(require_admin)
):
    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format"
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 10 MB"
        )
    file_hash = hashlib.sha256(content).hexdigest()
    if document_hash_exists(file_hash):
        raise HTTPException(
            status_code=409,
            detail="This document already exists."
        )

    stored_name = f"{uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / stored_name

    try:
        file_path.write_bytes(content)
    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Unable to save file"
        )
    finally:
        await file.close()


    # YAHAN SE NEW CODE ADD KARO
    try:
        extracted_text = extract_text(str(file_path))
    except Exception:
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=422,
            detail="Unable to extract document text"
        )

    if not extracted_text.strip():
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=422,
            detail="Document contains no extractable text"
        )

    # Step 1: Extracted text ko chunks mein divide karo
    masked_text = mask_pii(extracted_text)
    chunks = split_text(masked_text)

    # Step 2: Chunks ki embeddings ChromaDB mein store karo
    try:
        stored_chunks = store_document(
            document_id=file_path.stem,
            filename=file.filename,
            chunks=chunks,
            file_hash=file_hash
        )
    except Exception:
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Document indexing failed"
        )

    # Delete original file only after successful indexing
    if stored_chunks > 0:
        file_path.unlink(missing_ok=True)

    return {
    "message": "Document uploaded and indexed successfully",
    "filename": file.filename,
    "stored_name": stored_name,
    "size_bytes": len(content),
    "extracted_characters": len(extracted_text),
    "stored_chunks": stored_chunks
}

@router.get("/count")
def get_documents_count(
    admin: User = Depends(require_admin)
):
    documents = list_documents()

    return {
        "total_documents": len(documents)
    }

@router.get("")
def get_uploaded_documents(
    admin: User = Depends(require_admin)
):
    documents = list_documents()

    return {
        "total_documents": len(documents),
        "documents": documents
    }

class DocumentSearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@router.post("/search")
def search_uploaded_documents(
    data: DocumentSearchRequest,
    admin: User = Depends(require_admin)
):
    matches = search_documents(data.question, top_k=3)

    return {
        "question": data.question,
        "total_matches": len(matches),
        "matches": matches
    }

@router.post("/ask")
def ask_document(
    data: DocumentSearchRequest,
    admin: User = Depends(require_admin)
):
    result = generate_rag_answer(data.question)

    return {
        "question": data.question,
        **result
    }

@router.delete("/{document_id}")
def delete_uploaded_document(
    document_id: str,
    admin: User = Depends(require_admin)
):
    # Validate document ID
    try:
        UUID(document_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid document ID"
        )

    # Check whether document exists in ChromaDB
    documents = list_documents()

    if not any(
        doc["document_id"] == document_id
        for doc in documents
    ):
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    # Find original uploaded file
    matching_files = [
        path for path in UPLOAD_DIR.glob(f"{document_id}.*")
        if path.suffix.lower() in ALLOWED_EXTENSIONS
    ]

    if len(matching_files) != 1:
        raise HTTPException(
            status_code=409,
            detail="Original document file missing or ambiguous"
        )

    # Delete indexed chunks
    try:
        delete_document_vectors(document_id)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to delete document from vector database"
        )

    # Delete original file
    try:
        matching_files[0].unlink()
    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Indexed data deleted, but original file removal failed"
        )

    return {
        "message": "Document deleted successfully",
        "document_id": document_id
    }