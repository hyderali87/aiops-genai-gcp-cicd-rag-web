from __future__ import annotations

from typing import Iterable, List

from google import genai


def _extract_vector(response) -> List[float]:
    if hasattr(response, "embeddings") and response.embeddings:
        item = response.embeddings[0]
        if hasattr(item, "values"):
            return list(item.values)
        if isinstance(item, dict) and "values" in item:
            return list(item["values"])
    if hasattr(response, "embedding") and hasattr(response.embedding, "values"):
        return list(response.embedding.values)
    raise ValueError("Unable to extract embedding values from response.")


def embed_text(project_id: str, region: str, model: str, text: str) -> List[float]:
    client = genai.Client(vertexai=True, project=project_id, location=region)
    response = client.models.embed_content(
        model=model,
        contents=[text],
    )
    return _extract_vector(response)


def embed_many(project_id: str, region: str, model: str, texts: Iterable[str]) -> List[List[float]]:
    client = genai.Client(vertexai=True, project=project_id, location=region)
    vectors: List[List[float]] = []
    for text in texts:
        response = client.models.embed_content(model=model, contents=[text])
        vectors.append(_extract_vector(response))
    return vectors
