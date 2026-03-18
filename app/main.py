import json
from pathlib import Path
from typing import Dict

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse

from app.auth import verify_api_key
from app.inference import generate_answer
from app.models import (
    AlertSummaryRequest,
    GenerateRequest,
    GenerateResponse,
    IncidentTriageRequest,
)

app = FastAPI(title="AIOps GenAI App", version="3.0.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/")
def index() -> FileResponse:
    root = Path(__file__).resolve().parent.parent
    ui_file = root / "frontend" / "index.html"
    if not ui_file.exists():
        raise HTTPException(status_code=404, detail="Frontend not packaged.")
    return FileResponse(ui_file)


@app.post("/generate", response_model=GenerateResponse, dependencies=[Depends(verify_api_key)])
def generate(request: GenerateRequest) -> Dict:
    return generate_answer(
        user_query=request.query,
        context=request.context,
        use_rag=request.use_rag,
        use_live_ops=request.use_live_ops,
        allow_web_grounding=request.allow_web_grounding,
        top_k=request.top_k,
        metadata_filter=request.metadata_filter,
        service_name=request.service_name,
        environment=request.environment,
        severity=request.severity,
    )


@app.post("/summarize-alert", response_model=GenerateResponse, dependencies=[Depends(verify_api_key)])
def summarize_alert(request: AlertSummaryRequest) -> Dict:
    query = "Summarize this alert for an on-call engineer and propose safe first actions. Alert payload:\n" + json.dumps(
        request.alert_payload, indent=2, sort_keys=True
    )
    return generate_answer(
        user_query=query,
        use_rag=request.use_rag,
        use_live_ops=request.use_live_ops,
        allow_web_grounding=request.allow_web_grounding,
        top_k=request.top_k,
        service_name=request.service_name,
        environment=request.environment,
    )


@app.post("/incident-triage", response_model=GenerateResponse, dependencies=[Depends(verify_api_key)])
def incident_triage(request: IncidentTriageRequest) -> Dict:
    query = (
        f"Incident title: {request.incident_title}\n\n"
        f"Incident details:\n{request.incident_details or 'No extra details provided.'}\n\n"
        "Perform AIOps triage with likely causes and recommended next checks."
    )
    return generate_answer(
        user_query=query,
        use_rag=request.use_rag,
        use_live_ops=request.use_live_ops,
        allow_web_grounding=request.allow_web_grounding,
        top_k=request.top_k,
        service_name=request.service_name,
        environment=request.environment,
        severity=request.severity,
    )


@app.post("/rca-draft", response_model=GenerateResponse, dependencies=[Depends(verify_api_key)])
def rca_draft(request: IncidentTriageRequest) -> Dict:
    query = (
        f"Draft an RCA summary for incident: {request.incident_title}\n\n"
        f"Known incident details:\n{request.incident_details or 'No extra details provided.'}\n\n"
        "Structure the answer as: observations, likely causes, recommended next actions, and follow-up preventive controls."
    )
    return generate_answer(
        user_query=query,
        use_rag=request.use_rag,
        use_live_ops=request.use_live_ops,
        allow_web_grounding=request.allow_web_grounding,
        top_k=request.top_k,
        service_name=request.service_name,
        environment=request.environment,
        severity=request.severity,
    )
