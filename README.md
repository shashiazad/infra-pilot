# InfraPilot

InfraPilot is an agent-assisted Kubernetes incident investigator. It combines
live Kubernetes state, application logs, Prometheus metrics, operational
runbooks, and previous investigation history to produce an evidence-grounded
assessment. An operator can review a proposed remediation before the backend
executes a narrowly allow-listed Kubernetes action.

## How it works

```text
Incident
  -> FastAPI + PostgreSQL
  -> LangGraph investigation workflow
  -> MCP tools for Kubernetes and Prometheus
  -> runbook retrieval + historical context
  -> structured analysis and confidence
  -> human approval
  -> allow-listed Kubernetes remediation
```

The local demo deploys checkout, inventory, payment, PostgreSQL, and a load
generator into a kind cluster. Prometheus scrapes those same Kubernetes
workloads, so the agent's metrics, pod state, events, and logs describe one
consistent environment.

## Prerequisites

- Docker Desktop or another running Docker engine
- `kind`
- `kubectl`
- a Groq API key for AI investigations

Create a local configuration file and set `GROQ_API_KEY`:

```bash
cp .env.example .env
```

## Start the complete local environment

```bash
./scripts/start.sh
```

The script creates the `prod-demo-cluster` kind cluster when needed, builds and
loads the demo images, applies the Kubernetes manifests, and starts the
InfraPilot API, dashboard, PostgreSQL, and Prometheus with Docker Compose.

- Dashboard: http://127.0.0.1:3000
- InfraPilot API: http://127.0.0.1:8001/docs
- Prometheus: http://127.0.0.1:9090
- Kubernetes context: `kind-prod-demo-cluster`
- Kubernetes namespace: `prod-demo`

CPU and memory columns are optional in the local demo. They populate when a
Kubernetes Metrics Server is installed in the kind cluster; its absence does
not block log, event, deployment, pod, or Prometheus investigation tools.

Optional host-port overrides:

```bash
INFRA_WEB_PORT=3002 INFRA_API_PORT=8010 ./scripts/start.sh
```

Stop the application services while keeping the kind cluster:

```bash
./scripts/stop.sh
```

Remove application data or the demo cluster explicitly:

```bash
./scripts/stop.sh --volumes --delete-cluster
```

## Run an incident scenario

The load generator continuously exercises the checkout request path. Apply a
deterministic failure, create an incident in the dashboard, and run the
investigation:

```bash
./scripts/demo.sh db-outage
```

Available scenarios:

- `healthy` or `reset` restores the normal configuration
- `db-outage` scales the payment database to zero
- `bad-config` gives payment an invalid database host
- `high-latency` adds four seconds of inventory latency
- `readiness-failure` makes inventory pods fail readiness checks

Example incident input:

```text
Title: Checkout requests are failing
Service: prod-demo-payment
Severity: SEV-2
Description: Checkout traffic is returning HTTP 5xx responses after payment failures.
```

## Verify the project

Run the local checks:

```bash
uv run pytest -q
uv run ruff check .
uv run mypy app
npm --prefix frontend run lint
npm --prefix frontend run build
docker compose config --quiet
```

After `./scripts/start.sh`, verify the running stack:

```bash
curl --fail http://127.0.0.1:8001/api/v1/health
curl --fail http://127.0.0.1:3000/incidents
curl --fail http://127.0.0.1:9090/-/ready
kubectl --context kind-prod-demo-cluster -n prod-demo get deployments,pods
```

## Safety boundary

Infrastructure investigation tools are read-only. LLM-generated command text
is never executed. The current remediation executor accepts only
`RESTART_DEPLOYMENT`, requires an explicit approval record, and calls the
Kubernetes API directly.

This repository is a local engineering project, not a production incident
response service. Production deployment would still require authentication,
RBAC, tenant isolation, secret management, durable workflow workers, rate
limits, audit export, and a high-availability control plane.

## Development mode

Run the backend directly:

```bash
uv sync
uv run uvicorn app.main:app --reload
```

Run the frontend separately:

```bash
npm --prefix frontend install
npm --prefix frontend run dev
```
