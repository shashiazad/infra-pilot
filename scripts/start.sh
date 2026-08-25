#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLUSTER_NAME="prod-demo-cluster"
KUBE_CONTEXT="kind-${CLUSTER_NAME}"

cd "${PROJECT_ROOT}"

for required_command in docker kind kubectl; do
  if ! command -v "${required_command}" >/dev/null 2>&1; then
    echo "Missing required command: ${required_command}" >&2
    exit 1
  fi
done

if ! docker info >/dev/null 2>&1; then
  echo "Docker is not running. Start Docker Desktop and run this command again." >&2
  exit 1
fi

if ! kind get clusters | grep -qx "${CLUSTER_NAME}"; then
  kind create cluster --name "${CLUSTER_NAME}"
fi

docker build -t prod-demo/payment:latest demo/payment_service
docker build -t prod-demo/inventory:latest demo/inventory_service
docker build -t prod-demo/checkout:latest demo/checkout_service
docker build -t prod-demo/load-generator:latest demo/load_generator

kind load docker-image \
  prod-demo/payment:latest \
  prod-demo/inventory:latest \
  prod-demo/checkout:latest \
  prod-demo/load-generator:latest \
  --name "${CLUSTER_NAME}"

kubectl --context "${KUBE_CONTEXT}" apply \
  -f infrastructure/kubernetes/demo/namespace.yaml
kubectl --context "${KUBE_CONTEXT}" apply \
  -f infrastructure/kubernetes/demo/base

docker compose up --build --detach --wait --remove-orphans

echo
echo "InfraPilot is ready:"
echo "  Dashboard:  http://127.0.0.1:${INFRA_WEB_PORT:-3000}"
echo "  API docs:   http://127.0.0.1:${INFRA_API_PORT:-8001}/docs"
echo "  Prometheus: http://127.0.0.1:${PROMETHEUS_PORT:-9090}"

if [[ -z "${GROQ_API_KEY:-}" ]] && ! grep -Eq '^GROQ_API_KEY=.+$' .env 2>/dev/null; then
  echo
  echo "Add GROQ_API_KEY to .env before running an AI investigation."
fi
