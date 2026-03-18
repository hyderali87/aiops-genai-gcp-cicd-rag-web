from pathlib import Path
from typing import Any, Dict, List, Optional


def load_system_prompt(path: str) -> str:
    prompt_path = Path(path)
    if not prompt_path.exists():
        return (
            "You are an AIOps copilot. Use retrieved docs and live telemetry, avoid invented root causes, "
            "and recommend safe next checks."
        )
    return prompt_path.read_text(encoding="utf-8")


def _format_list(items: List[str]) -> str:
    return "\n".join(f"- {item}" for item in items) if items else "- none"


def _format_live_context(live_context: Optional[Dict[str, Any]]) -> str:
    if not live_context:
        return ""
    metrics = live_context.get("metrics", {}) or {}
    logs = live_context.get("logs", []) or []
    tickets = live_context.get("tickets", []) or []
    assets = live_context.get("assets", []) or []
    deployment = live_context.get("deployment")
    alert_summary = live_context.get("alert_summary")
    parts = [
        "Live Operational Context:",
        f"Service: {live_context.get('service_name')}",
        f"Environment: {live_context.get('environment')}",
        f"Current Alert Summary: {alert_summary or 'unknown'}",
        f"Current Deployment: {deployment or 'unknown'}",
        f"Metrics: {metrics}",
        "Recent Log Highlights:",
        _format_list(logs),
        "Related Tickets:",
        _format_list([f"{item.get('system')} {item.get('id')}: {item.get('title')}" for item in tickets]),
        "Related Assets:",
        _format_list(assets),
    ]
    return "\n".join(parts)


def build_user_prompt(
    user_query: str,
    context: Optional[str] = None,
    live_context: Optional[Dict[str, Any]] = None,
    allow_web_grounding: bool = False,
    instructions: Optional[str] = None,
    severity: Optional[str] = None,
) -> str:
    parts = [
        "Act as an AIOps assistant for SRE and cloud operations teams.",
        "Use private retrieved context when provided.",
        "Use live operational context when provided and treat it as current evidence.",
        "Do not invent incidents, metrics, owners, or actions taken.",
        "Return three sections in plain text: 1) observation summary, 2) likely causes, 3) recommended next actions.",
        "Recommend safe and reversible actions first. Mention when human approval is needed.",
    ]
    if severity:
        parts.append(f"Current incident severity context: {severity}.")
    if allow_web_grounding:
        parts.append(
            "You may use Google Search grounding only for public current facts such as vendor advisories, CVEs, outage notices, or release notes."
        )
    if instructions:
        parts.append(instructions)

    prompt = ["Instructions:\n" + "\n".join(f"- {p}" for p in parts)]
    if context:
        prompt.append(f"Retrieved Private Context:\n{context}")
    live_text = _format_live_context(live_context)
    if live_text:
        prompt.append(live_text)
    prompt.append(f"Operator Query:\n{user_query}")
    return "\n\n".join(prompt)


def rag_sources_to_response_items(chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for chunk in chunks:
        metadata = chunk.get("metadata", {}) or {}
        items.append(
            {
                "type": "rag",
                "title": metadata.get("source_name") or metadata.get("source") or chunk.get("id"),
                "snippet": chunk.get("text", "")[:300],
                "score": chunk.get("score"),
                "metadata": metadata,
            }
        )
    return items


def live_context_to_sources(live_context: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not live_context:
        return []
    items: List[Dict[str, Any]] = []
    alert_summary = live_context.get("alert_summary")
    if alert_summary:
        items.append(
            {
                "type": "live_ops",
                "title": f"{live_context.get('service_name', 'service')} current alert state",
                "snippet": alert_summary,
                "metadata": {
                    "environment": live_context.get("environment"),
                    "deployment": live_context.get("deployment"),
                },
            }
        )
    for ticket in live_context.get("tickets", []) or []:
        items.append(
            {
                "type": "live_ops",
                "title": f"{ticket.get('system')} {ticket.get('id')}",
                "snippet": ticket.get("title"),
                "metadata": ticket,
            }
        )
    return items


def parse_structured_sections(answer: str) -> Dict[str, List[str]]:
    probable_causes: List[str] = []
    recommended_actions: List[str] = []
    current = None
    for raw_line in answer.splitlines():
        line = raw_line.strip()
        lower = line.lower()
        if "likely causes" in lower:
            current = "causes"
            continue
        if "recommended next actions" in lower:
            current = "actions"
            continue
        if line.startswith("- "):
            if current == "causes":
                probable_causes.append(line[2:].strip())
            elif current == "actions":
                recommended_actions.append(line[2:].strip())
    return {
        "probable_causes": probable_causes,
        "recommended_actions": recommended_actions,
    }
