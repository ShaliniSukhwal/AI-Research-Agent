
import logging
import os
from urllib.parse import urlparse

from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

logger = logging.getLogger(__name__)

MAX_RESULTS = 5
MAX_CONTENT_CHARS = 1500

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def general_web_search(question: str) -> dict:
    question = question.strip()

    if not question or len(question) > 2000:
        return {
            "source": "none",
            "results": [],
            "status": "error",
            "message": "Invalid search query.",
        }

    try:
        response = tavily.search(
            query=question,
            search_depth="basic",
            max_results=MAX_RESULTS,
            include_answer=False,
        )

        results = []

        for item in response.get("results", []):
            url = str(item.get("url") or "").strip()
            parsed = urlparse(url)

            if (
                parsed.scheme not in ("http", "https")
                or not parsed.netloc
                or parsed.username
                or parsed.password
            ):
                continue

            content = str(item.get("content") or "").strip()
            if not content:
                continue

            results.append({
                "title": str(item.get("title") or "")[:200],
                "url": url,
                "content": content[:MAX_CONTENT_CHARS],
            })

        return {
            "source": "web",
            "results": results,
            "status": "success",
        }

    except Exception:
        logger.exception("Tavily search failed")

        return {
            "source": "none",
            "results": [],
            "status": "error",
            "message": "Web search temporarily unavailable.",
        }
