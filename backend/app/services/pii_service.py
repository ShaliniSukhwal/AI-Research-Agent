
import re


def mask_pii(text: str) -> str:
    """Mask common email addresses and Indian mobile numbers."""

    # Mask email addresses
    text = re.sub(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "[EMAIL_MASKED]",
        text
    )

    # Mask Indian mobile numbers (optional +91 or 0 prefix)
    text = re.sub(
        r"(?<!\w)(?:(?:\+91|91|0)[\s-]?)?[6-9]\d{9}(?!\w)",
        "[PHONE_MASKED]",
        text
    )

    # Mask Aadhaar numbers (12 digits, with or without spaces)
    text = re.sub(
        r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)",
        "[AADHAAR_MASKED]",
        text
    )

    # Mask PAN numbers (e.g. ABCDE1234F)
    text = re.sub(
        r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
        "[PAN_MASKED]",
        text,
        flags=re.IGNORECASE
    )
    
    return text
