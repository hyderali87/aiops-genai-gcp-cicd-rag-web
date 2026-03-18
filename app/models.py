from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class SourceItem(BaseModel):
    type: str = Field(..., description="rag, live_ops, or web")
    title: Optional[str] = None
    uri: Optional[str] = None
    snippet: Optional[str] = None
    score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class GenerateRequest(BaseModel):
    query: str = Field(..., description="User question")
    context: Optional[str] = Field(default=None, description="Optional manual context override")
    use_rag: bool = Field(default=True, description="Whether to retrieve private context")
    use_live_ops: bool = Field(default=True, description="Whether to attach live operational context")
    allow_web_grounding: Optional[bool] = Field(default=None, description="Whether Gemini may use Google Search")
    service_name: Optional[str] = None
    environment: Optional[str] = Field(default="prod")
    severity: Optional[str] = None
    top_k: Optional[int] = Field(default=None, ge=1, le=20)
    metadata_filter: Optional[Dict[str, Any]] = None


class AlertSummaryRequest(BaseModel):
    alert_payload: Dict[str, Any]
    service_name: Optional[str] = None
    environment: Optional[str] = Field(default="prod")
    use_rag: bool = True
    use_live_ops: bool = True
    allow_web_grounding: Optional[bool] = None
    top_k: Optional[int] = Field(default=None, ge=1, le=20)


class IncidentTriageRequest(BaseModel):
    incident_title: str
    incident_details: Optional[str] = None
    service_name: Optional[str] = None
    environment: Optional[str] = Field(default="prod")
    severity: Optional[str] = None
    use_rag: bool = True
    use_live_ops: bool = True
    allow_web_grounding: Optional[bool] = None
    top_k: Optional[int] = Field(default=None, ge=1, le=20)


class GenerateResponse(BaseModel):
    model: str
    answer: str
    usage: Optional[dict] = None
    sources: List[SourceItem] = Field(default_factory=list)
    retrieval_summary: Optional[Dict[str, Any]] = None
    live_context: Optional[Dict[str, Any]] = None
    probable_causes: List[str] = Field(default_factory=list)
    recommended_actions: List[str] = Field(default_factory=list)
