import json
import os
from dataclasses import dataclass
from typing import Any, Dict, Optional

from google import genai
from google.genai import types

from app.config import load_settings
from app.prompt_builder import (
    build_user_prompt,
    live_context_to_sources,
    load_system_prompt,
    parse_structured_sections,
    rag_sources_to_response_items,
)
from app.retriever import format_chunks_as_context, retrieve_context
from app.secrets_util import access_secret_text
from app.web_grounding import build_google_search_tool, extract_grounding_sources
from connectors import get_live_context


@dataclass
class AppConfig:
    temperature: float = 0.2
    max_output_tokens: int = 1024


def get_runtime_config() -> AppConfig:
    project_id = os.environ["PROJECT_ID"]
    secret_name = os.getenv("APP_CONFIG_SECRET_NAME", "app-config-json")
    raw = access_secret_text(project_id, secret_name)
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return AppConfig()
    return AppConfig(
        temperature=float(payload.get("temperature", 0.2)),
        max_output_tokens=int(payload.get("max_output_tokens", 1024)),
    )


def get_current_model_name() -> str:
    project_id = os.environ["PROJECT_ID"]
    secret_name = os.getenv("MODEL_SECRET_NAME", "current-tuned-model")
    model_name = access_secret_text(project_id, secret_name).strip()
    if not model_name:
        raise ValueError("Current model secret is empty.")
    return model_name


def _extract_text(response: Any) -> str:
    text = getattr(response, "text", None)
    if text:
        return text
    if hasattr(response, "candidates"):
        try:
            return response.candidates[0].content.parts[0].text
        except Exception:
            return ""
    return ""


def generate_answer(
    user_query: str,
    context: Optional[str] = None,
    use_rag: bool = True,
    use_live_ops: bool = True,
    allow_web_grounding: Optional[bool] = None,
    top_k: Optional[int] = None,
    metadata_filter: Optional[Dict[str, Any]] = None,
    service_name: Optional[str] = None,
    environment: Optional[str] = None,
    severity: Optional[str] = None,
) -> Dict[str, Any]:
    settings = load_settings()
    project_id = settings.project_id
    region = settings.region

    system_prompt = load_system_prompt(
        os.getenv("SYSTEM_PROMPT_PATH", "/app/prompts/system_prompt.txt")
    )
    runtime_config = get_runtime_config()
    model_name = get_current_model_name()
    enable_web_grounding = (
        settings.allow_web_grounding_default if allow_web_grounding is None else allow_web_grounding
    )

    retrieval = {"chunks": [], "summary": None}
    response_sources = []
    live_context = None

    combined_filter = dict(metadata_filter or {})
    if service_name:
        combined_filter.setdefault("service_name", service_name)
    if environment:
        combined_filter.setdefault("environment", environment)

    if use_rag and not context:
        retrieval = retrieve_context(
            query=user_query,
            top_k=top_k,
            metadata_filter=combined_filter or None,
        )
        context = format_chunks_as_context(retrieval["chunks"])
        response_sources.extend(rag_sources_to_response_items(retrieval["chunks"]))

    if use_live_ops:
        live_context = get_live_context(
            service_name=service_name,
            environment=environment,
        )
        response_sources.extend(live_context_to_sources(live_context))

    prompt = build_user_prompt(
        user_query=user_query,
        context=context,
        live_context=live_context,
        allow_web_grounding=enable_web_grounding,
        severity=severity,
    )

    client = genai.Client(vertexai=True, project=project_id, location=region)

    config_kwargs = {
        "system_instruction": system_prompt,
        "temperature": runtime_config.temperature,
        "max_output_tokens": runtime_config.max_output_tokens,
    }
    if enable_web_grounding:
        config_kwargs["tools"] = [build_google_search_tool(types)]

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(**config_kwargs),
    )

    answer_text = _extract_text(response)
    response_sources.extend(extract_grounding_sources(response))
    structured = parse_structured_sections(answer_text)

    return {
        "model": model_name,
        "answer": answer_text,
        "usage": getattr(response, "usage_metadata", None),
        "sources": response_sources,
        "retrieval_summary": retrieval.get("summary"),
        "live_context": live_context,
        "probable_causes": structured.get("probable_causes", []),
        "recommended_actions": structured.get("recommended_actions", []),
    }
