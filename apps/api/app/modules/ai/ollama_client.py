import json
import requests

from app.core.config import settings


def ask_ollama_json(prompt: str) -> dict:
    response = requests.post(
        f"{settings.OLLAMA_BASE_URL}/api/generate",
        json={
            "model": settings.LLM_MODEL,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        },
        timeout=120,
    )

    response.raise_for_status()

    data = response.json()
    return json.loads(data["response"])



def ask_ollama_text(prompt: str) -> str:
    response = requests.post(
        f"{settings.OLLAMA_BASE_URL}/api/generate",
        json={
            "model": settings.LLM_MODEL,
            "prompt": prompt,
            "stream": False,
        },
        timeout=120,
    )

    if not response.ok:
        print("OLLAMA ERROR:", response.status_code, response.text)
        response.raise_for_status()

    data = response.json()
    return data["response"]