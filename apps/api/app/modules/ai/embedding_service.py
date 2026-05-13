import requests

from app.core.config import settings


def create_embedding(text: str) -> list[float]:
    response = requests.post(
        f"{settings.OLLAMA_BASE_URL}/api/embeddings",
        json={
            "model": settings.EMBEDDING_MODEL,
            "prompt": text,
        },
        timeout=120,
    )

    if not response.ok:
        print("EMBEDDING ERROR:", response.status_code, response.text)
        response.raise_for_status()

    data = response.json()
    return data["embedding"]