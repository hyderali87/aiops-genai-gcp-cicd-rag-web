resource "google_cloud_run_v2_service" "app" {
  name     = var.service_name
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {
    service_account = google_service_account.app.email
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${var.artifact_repository}/${var.service_name}:latest"
      env { name = "PROJECT_ID" value = var.project_id }
      env { name = "REGION" value = var.region }
      env { name = "MODEL_SECRET_NAME" value = "current-tuned-model" }
      env { name = "APP_CONFIG_SECRET_NAME" value = "app-config-json" }
      env { name = "API_KEY_SECRET_NAME" value = "bfsi-api-key" }
      env { name = "REQUIRE_API_KEY" value = "false" }
      env { name = "SYSTEM_PROMPT_PATH" value = "/app/prompts/system_prompt.txt" }
      env { name = "VECTOR_BACKEND" value = "local-jsonl" }
      env { name = "VECTOR_STORE_PATH" value = "/app/data/vector_store.jsonl" }
      env { name = "EMBEDDING_MODEL" value = "text-embedding-005" }
      env { name = "DEFAULT_TOP_K" value = "5" }
      env { name = "ALLOW_WEB_GROUNDING_DEFAULT" value = "false" }
      env { name = "USE_MOCK_LIVE_CONTEXT" value = "true" }
      env { name = "MOCK_LIVE_CONTEXT_PATH" value = "/app/data/mock_live_context.json" }
    }
  }
}

resource "google_cloud_run_service_iam_member" "public" {
  project  = var.project_id
  location = var.region
  service  = google_cloud_run_v2_service.app.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
