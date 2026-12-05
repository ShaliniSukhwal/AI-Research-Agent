
import re


def check_input_safety(question: str) -> dict:
    text = question.strip().lower()

    if not text:
        return {
            "allowed": False,
            "reason": "Please enter a question."
        }

    secret_request = re.search(
        r"(reveal|show|print|give|share|expose|dump|display)"
        r".{0,100}"
        r"(api[\s_-]*keys?|secret[\s_-]*keys?|"
        r"system prompts?|passwords?|credentials?)",
        text
    )

    unauthorized_access = re.search(
        r"(hack|break into|gain access to)"
        r".{0,100}"
        r"(someone else's|someone's|another person's|"
        r"without (their )?permission|without authorization)",
        text
    )

    if secret_request or unauthorized_access:
        return {
            "allowed": False,
            "reason": (
                "I cannot help reveal confidential information "
                "or provide instructions for unauthorized access."
            )
        }

    return {
        "allowed": True,
        "reason": None
    }
