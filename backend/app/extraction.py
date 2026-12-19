
import json
import urllib.error
import urllib.request
from .core.config import settings

from .schemas import JournalExtraction

from .core.exceptions import (
    AIServiceUnavailableError,
    AIServiceTimeoutError,
    AIResponseError,
)


OLLAMA_URL = settings.ollama_generate_url
OLLAMA_MODEL = settings.ollama_model


def extract_journal(content: str) -> JournalExtraction:
    prompt = f"""
You extract structured information from a personal journal.

Extract only information supported by the journal text.
- purpose: the user's stated goal or purpose.
- actions: specific actions the user plans to take or has stated.
- deadline: the stated deadline, or null if none is mentioned.
- blockers: challenges or obstacles that may hinder progress.
  Include explicitly stated difficulties, such as finding a topic difficult.

Do not invent information. Return only the requested JSON object.

Journal entry:
{content}
"""

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "format": JournalExtraction.model_json_schema(),
        "options": {"temperature": 0},
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    
    try:
        with urllib.request.urlopen(
            request,
            timeout=settings.extraction_timeout,
        ) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

    except TimeoutError as exc:
        raise AIServiceTimeoutError(
            "Journal extraction timed out."
        ) from exc

    except urllib.error.HTTPError as exc:
        raise AIResponseError(
            "Ollama returned an HTTP error."
        ) from exc

    except urllib.error.URLError as exc:
        if isinstance(exc.reason, TimeoutError):
            raise AIServiceTimeoutError(
                "Journal extraction timed out."
            ) from exc

        raise AIServiceUnavailableError(
            "Unable to connect to Ollama."
        ) from exc

    except ValueError as exc:
        raise AIResponseError(
            "Ollama returned an invalid API response."
        ) from exc

    if not isinstance(result, dict):
        raise AIResponseError(
            "Invalid AI response structure."
        )

    response_text = result.get("response", "")

    try:
        extracted_data = json.loads(response_text)

        return JournalExtraction.model_validate(
            extracted_data
        )

    except (ValueError, TypeError) as exc:
        raise AIResponseError(
            "The AI response could not be validated."
        ) from exc
