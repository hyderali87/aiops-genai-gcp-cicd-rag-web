# AIOps GenAI on GCP with RAG, Live Ops Connectors, and Web Grounding

This package converts the earlier BFSI sample into an **AIOps copilot** for SRE, cloud operations, and platform teams.

## What it does

- Serves a FastAPI + browser UI on Cloud Run
- Uses **private RAG** over runbooks, SOPs, architecture notes, and prior incidents
- Can enrich answers with **live operational context** from connectors
- Can optionally use **Google Search grounding** for current public facts like vendor advisories or CVEs
- Keeps the vector backend modular: this sample ships with a **local JSONL vector store** for simplicity, but the retriever adapter can be swapped with Vertex AI Search, Vertex AI Vector Search, or BigQuery-based retrieval

## Major endpoints

- `GET /health`
- `GET /`
- `POST /generate`
- `POST /summarize-alert`
- `POST /incident-triage`
- `POST /rca-draft`

## Request pattern

Typical request body for `/generate`:

```json
{
  "query": "Why is checkout-api showing 5xx errors after the last deploy?",
  "use_rag": true,
  "use_live_ops": true,
  "allow_web_grounding": false,
  "service_name": "checkout-api",
  "environment": "prod",
  "severity": "sev2",
  "top_k": 5
}
```

## Included sample content

- `sample_docs/` contains example runbooks and past incident notes
- `data/mock_live_context.json` contains mocked live telemetry for local testing
- `connectors/` contains adapters for Cloud Logging, Cloud Monitoring, Prometheus, Grafana, ServiceNow, Jira, GKE, and Asset Inventory

## Connector model

The package is safe by default:
- If no live connector credentials/config are present, the app falls back to **mock live context**
- The connectors are read-only and return normalized context for the prompt
- No autonomous remediation is executed

## Production upgrades you would usually make

1. Replace `VECTOR_BACKEND=local-jsonl` with a managed backend
2. Point connectors at Cloud Logging / Monitoring / Prometheus / Grafana / ServiceNow / Jira
3. Enable authenticated Cloud Run access
4. Add audit logging and feedback capture
5. Optionally add human-approved remediation workflows

## Local ingestion

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r app/requirements.txt
PYTHONPATH=. python ingestion/run_ingestion.py       --input-dir sample_docs       --output-store data/vector_store.jsonl       --project-id "$PROJECT_ID"       --region "$REGION"       --embedding-model text-embedding-005
```

## Deployment

Reuse the same GCP deployment approach as the prior package:
- Terraform for Artifact Registry, Cloud Run, Secret Manager, bucket, IAM
- Cloud Build for app deployment and ingestion
- Secret Manager for the model pointer, API key, and app config

The Cloud Run service now exposes an AIOps-oriented frontend and APIs.
