resource "google_cloudbuild_trigger" "ingestion_trigger" {
  name = "aiops-ingestion-trigger"

  github {
    owner = var.github_owner
    name  = var.github_repo
    push {
      branch = "^${var.github_branch}$"
    }
  }

  filename = "cloudbuild.ingest.yaml"
}
