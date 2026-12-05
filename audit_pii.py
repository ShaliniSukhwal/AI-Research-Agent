
import re
from collections import Counter

from backend.app.services.vector_service import collection

data = collection.get(include=["documents", "metadatas"])

patterns = {
    "Email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "Phone": r"(?<!\w)(?:(?:\+91|91|0)[\s-]?)?[6-9]\d{9}(?!\w)",
    "Aadhaar-like": r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)",
    "PAN-like": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
}

findings = Counter()
affected_files = set()

for document, metadata in zip(
    data["documents"] or [],
    data["metadatas"] or []
):
    if not document:
        continue

    filename = (metadata or {}).get("filename", "Unknown")

    for pii_type, pattern in patterns.items():
        count = len(re.findall(pattern, document, re.IGNORECASE))

        if count:
            findings[pii_type] += count
            affected_files.add(filename)

print("Total indexed chunks:", len(data["ids"]))
print("PII pattern matches:", dict(findings))
print("Affected files:", sorted(affected_files))


print("\n--- PII Match Verification ---")

for document, metadata in zip(
    data["documents"] or [],
    data["metadatas"] or []
):
    filename = (metadata or {}).get("filename", "Unknown")

    if filename != "rrb.pdf" or not document:
        continue

    for pii_type, pattern in patterns.items():
        matches = list(re.finditer(
            pattern, document, re.IGNORECASE
        ))

        if matches:
            print(f"\nFile: {filename}")
            print(f"PII Type: {pii_type}")
            print(f"Matches: {len(matches)}")

            for match in matches:
                value = match.group()
                print(
                    "Masked match:",
                    value[:2] + "***" + value[-2:]
                )
