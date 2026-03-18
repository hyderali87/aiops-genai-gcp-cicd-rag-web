# checkout-api 5xx spike runbook

Service: checkout-api
Environment: prod
Team: payments-sre
Document Type: runbook
Platform: gke
Component: application

## Symptom
Elevated 5xx responses from checkout-api after deployment or downstream payment-gateway latency.

## Immediate checks
1. Inspect the last two deployments and compare replica revisions.
2. Check pod restart count and CrashLoopBackOff status in `payments-prod`.
3. Review application logs for `timeout`, `connection reset`, and `upstream` failures.
4. Compare p95 latency on payment-gateway and redis-session.
5. If a fresh release correlates with the error spike, consider rollback after confirming blast radius.

## Safe first actions
- Pause progressive rollout if active.
- Scale up healthy prior revision only after verifying the issue is application-specific.
- Escalate to payments-sre if customer checkout failure rate exceeds 3 percent.
