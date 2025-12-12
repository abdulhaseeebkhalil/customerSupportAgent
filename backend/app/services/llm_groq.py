import requests
from typing import Any, Dict, List

from ..config import GROQ_API_KEY, GROQ_MODEL

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

class GroqError(RuntimeError):
    pass

def chat(messages: List[Dict[str, str]], temperature: float = 0.2) -> str:
    if not GROQ_API_KEY:
        raise GroqError("Missing GROQ_API_KEY. Put it in backend/.env")

    payload: Dict[str, Any] = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": temperature,
    }

    r = requests.post(
        GROQ_URL,
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=30,
    )

    if r.status_code >= 400:
        raise GroqError(f"Groq error {r.status_code}: {r.text}")

    data = r.json()
    return data["choices"][0]["message"]["content"]
