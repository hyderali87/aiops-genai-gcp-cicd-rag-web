from __future__ import annotations

import re
from typing import Dict, Iterable, List


def _extract_metadata(text: str, source_name: str) -> Dict:
    metadata = {"source_name": source_name}
    patterns = {
        "service_name": r"(?im)^Service:\s*(.+)$",
        "environment": r"(?im)^Environment:\s*(.+)$",
        "team": r"(?im)^Team:\s*(.+)$",
        "document_type": r"(?im)^Document Type:\s*(.+)$",
        "platform": r"(?im)^Platform:\s*(.+)$",
        "component": r"(?im)^Component:\s*(.+)$",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, text)
        if match:
            metadata[key] = match.group(1).strip()
    return metadata


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 150) -> List[str]:
    if not text.strip():
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


def build_chunks(documents: Iterable[Dict]) -> List[Dict]:
    rows: List[Dict] = []
    for doc in documents:
        source_name = doc["source_name"]
        metadata = _extract_metadata(doc["text"], source_name)
        for idx, chunk in enumerate(chunk_text(doc["text"]), start=1):
            rows.append(
                {
                    "id": f"{source_name}-chunk-{idx}",
                    "text": chunk,
                    "metadata": metadata,
                }
            )
    return rows
