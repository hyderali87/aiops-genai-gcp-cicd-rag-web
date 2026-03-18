from __future__ import annotations

from typing import Any, Dict, List


def build_google_search_tool(types_module):
    """Best-effort builder across python-genai SDK revisions."""
    if hasattr(types_module, "GoogleSearch"):
        return types_module.Tool(google_search=types_module.GoogleSearch())
    if hasattr(types_module, "GoogleSearchRetrieval"):
        dynamic = None
        if hasattr(types_module, "DynamicRetrievalConfig"):
            mode = getattr(types_module.DynamicRetrievalConfig, "Mode", None)
            dynamic = types_module.DynamicRetrievalConfig(
                dynamic_threshold=0.3,
                mode=getattr(mode, "MODE_DYNAMIC", None) if mode else None,
            )
        return types_module.Tool(
            google_search_retrieval=types_module.GoogleSearchRetrieval(
                dynamic_retrieval_config=dynamic
            )
        )
    raise NotImplementedError("Installed SDK version does not expose Google Search grounding tool types.")


def extract_grounding_sources(response: Any) -> List[Dict[str, Any]]:
    sources: List[Dict[str, Any]] = []
    candidates = getattr(response, "candidates", None) or []
    for candidate in candidates:
        metadata = getattr(candidate, "grounding_metadata", None)
        if not metadata:
            continue
        supports = getattr(metadata, "grounding_supports", None) or []
        chunks = getattr(metadata, "grounding_chunks", None) or []
        if chunks:
            for chunk in chunks:
                web = getattr(chunk, "web", None) or {}
                uri = getattr(web, "uri", None) if not isinstance(web, dict) else web.get("uri")
                title = getattr(web, "title", None) if not isinstance(web, dict) else web.get("title")
                sources.append({"type": "web", "title": title, "uri": uri, "metadata": {}})
        elif supports:
            for support in supports:
                segment = getattr(support, "segment", None)
                snippet = getattr(segment, "text", None) if segment else None
                sources.append({"type": "web", "snippet": snippet, "metadata": {}})
    deduped: List[Dict[str, Any]] = []
    seen = set()
    for item in sources:
        key = (item.get("title"), item.get("uri"), item.get("snippet"))
        if key not in seen:
            seen.add(key)
            deduped.append(item)
    return deduped
