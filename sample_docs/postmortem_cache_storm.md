# Prior Incident INC-241 - cache connection storm

Service: checkout-api
Environment: prod
Team: payments-sre
Document Type: incident
Platform: gke
Component: redis-session

Summary:
During a traffic surge, a mis-sized connection pool exhausted redis-session connections. checkout-api began returning intermittent 502 and 504 responses.

Signals:
- Pod restarts remained low
- Redis connection errors spiked sharply
- App latency increased before CPU saturation

Effective remediation:
- Increase connection pool caps carefully
- Tune retry backoff
- Roll back the release that removed connection reuse
