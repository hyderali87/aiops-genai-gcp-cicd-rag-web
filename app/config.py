import os
from dataclasses import dataclass


@dataclass
class RuntimeSettings:
    project_id: str
    region: str
    vector_backend: str = "local-jsonl"
    vector_store_path: str = "/app/data/vector_store.jsonl"
    embedding_model: str = "text-embedding-005"
    default_top_k: int = 5
    max_context_chunks: int = 8
    allow_web_grounding_default: bool = False
    web_grounding_max_searches: int = 3
    use_mock_live_context: bool = True
    mock_live_context_path: str = "/app/data/mock_live_context.json"


def load_settings() -> RuntimeSettings:
    return RuntimeSettings(
        project_id=os.environ["PROJECT_ID"],
        region=os.environ["REGION"],
        vector_backend=os.getenv("VECTOR_BACKEND", "local-jsonl"),
        vector_store_path=os.getenv("VECTOR_STORE_PATH", "/app/data/vector_store.jsonl"),
        embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-005"),
        default_top_k=int(os.getenv("DEFAULT_TOP_K", "5")),
        max_context_chunks=int(os.getenv("MAX_CONTEXT_CHUNKS", "8")),
        allow_web_grounding_default=os.getenv("ALLOW_WEB_GROUNDING_DEFAULT", "false").lower() == "true",
        web_grounding_max_searches=int(os.getenv("WEB_GROUNDING_MAX_SEARCHES", "3")),
        use_mock_live_context=os.getenv("USE_MOCK_LIVE_CONTEXT", "true").lower() == "true",
        mock_live_context_path=os.getenv("MOCK_LIVE_CONTEXT_PATH", "/app/data/mock_live_context.json"),
    )
