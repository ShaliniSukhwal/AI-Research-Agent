
import os
import time
import logging

from dotenv import load_dotenv
from fastapi import HTTPException
from google import genai
from google.genai import types
from google.genai.errors import ServerError, ClientError

load_dotenv()

logger = logging.getLogger(__name__)

PRIMARY_MODEL = "gemini-3.5-flash-lite"
FALLBACK_MODEL = "gemini-3.8-flash"

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(timeout=20000),
)


def generate_llm_response(prompt: str) -> str:
    models = [PRIMARY_MODEL, FALLBACK_MODEL]

    for model_name in models:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )

                if response.text and response.text.strip():
                    return response.text.strip()

                logger.warning(
                    "Empty response from model %s",
                    model_name,
                )
                break

            except (ServerError, ClientError, TimeoutError) as error:
                status_code = getattr(error, "code", None)
                print(f"Gemini Error | Status: {status_code} | Details: {str(error)[:500]}")

                logger.warning(
                    "Model %s failed on attempt %s: %s",
                    model_name,
                    attempt + 1,
                    type(error).__name__,
                )

                if (
                    status_code not in RETRYABLE_STATUS_CODES
                    and not isinstance(error, TimeoutError)
                ):
                    break

                if attempt == 0:
                    time.sleep(1)

            except Exception:
                logger.exception(
                    "Unexpected LLM error for %s",
                    model_name,
                )
                break

    raise HTTPException(
        status_code=503,
        detail=(
            "AI service temporarily unavailable. "
            "Please try again later."
        ),
    )
