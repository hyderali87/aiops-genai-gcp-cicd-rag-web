import json
from pathlib import Path
from typing import Any, Dict, Optional

from app.config import load_settings


def _load_mock_context(service_name: Optional[str], environment: Optional[str]) -> Optional[Dict[str, Any]]:
    settings = load_settings()
    mock_path = Path(settings.mock_live_context_path)
    if not settings.use_mock_live_context or not mock_path.exists():
        return None
    payload = json.loads(mock_path.read_text(encoding="utf-8"))
    for item in payload.get("services", []):
        if service_name and item.get("service_name") != service_name:
            continue
        if environment and item.get("environment") != environment:
            continue
        return item
    return None


def get_live_context(service_name: Optional[str] = None, environment: Optional[str] = None) -> Optional[Dict[str, Any]]:
    return _load_mock_context(service_name=service_name, environment=environment)
