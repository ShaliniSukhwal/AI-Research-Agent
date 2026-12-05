
from pathlib import Path

from pypdf import PdfReader
from docx import Document
import pandas as pd


def extract_text(file_path: str) -> str:
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".txt":
        return path.read_text(encoding="utf-8")

    elif extension == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif extension == ".docx":
        doc = Document(str(path))
        return "\n".join(
            paragraph.text for paragraph in doc.paragraphs
        )

    elif extension == ".csv":
        df = pd.read_csv(path)
        return df.to_csv(index=False)

    elif extension == ".xlsx":
        sheets = pd.read_excel(path, sheet_name=None)
        return "\n".join(
            f"Sheet: {name}\n{df.to_csv(index=False)}"
            for name, df in sheets.items()
        )

    raise ValueError("Unsupported file format")

def split_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk settings")

    chunks = []
    step = chunk_size - overlap

    for start in range(0, len(text), step):
        chunk = text[start:start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

        if start + chunk_size >= len(text):
            break

    return chunks