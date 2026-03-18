from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable, List

from pypdf import PdfReader


def parse_document(path: Path) -> Dict:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(str(path))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    elif suffix in {".txt", ".md"}:
        text = path.read_text(encoding="utf-8")
    elif suffix == ".json":
        text = json.dumps(json.loads(path.read_text(encoding="utf-8")), indent=2)
    else:
        raise ValueError(f"Unsupported document type: {suffix}")

    return {
        "source_name": path.name,
        "text": text,
    }


def parse_directory(input_dir: str) -> List[Dict]:
    rows: List[Dict] = []
    for path in sorted(Path(input_dir).glob("**/*")):
        if path.is_file() and path.suffix.lower() in {".txt", ".md", ".json", ".pdf"}:
            rows.append(parse_document(path))
    return rows
