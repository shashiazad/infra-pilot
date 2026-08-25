#!/usr/bin/env bash

set -euo pipefail

CONTEXT="kind-prod-demo-cluster"
NAMESPACE="prod-demo"
SCENARIO="${1:-}"

case "${SCENARIO}" in
  healthy|reset)
    kubectl --context "${CONTEXT}" -n "${NAMESPACE}" scale \
      deployment/prod-demo-postgres --replicas=1
    kubectl --context "${CONTEXT}" -n "${NAMESPACE}" set env \
      deployment/prod-demo-payment DB_HOST=prod-demo-postgres
    kubectl --context "${CONTEXT}" -n "${NAMESPACE}" set env \
      deployment/prod-demo-inventory DELAY_SECONDS=0 FAIL_READINESS=false
    for deployment in \
      prod-demo-postgres \
      prod-demo-payment \
      prod-demo-inventory \
      prod-demo-checkout; do
      kubectl --context "${CONTEXT}" -n "${NAMESPACE}" rollout status \
        "deployment/${deployment}" --timeout=120s
    done
    ;;
  db-outage)
    kubectl --context "${CONTEXT}" -n "${NAMESPACE}" scale \
      deployment/prod-demo-postgres --replicas=0
    ;;
  bad-config)
    kubectl --context "${CONTEXT}" -n "${NAMESPACE}" set env \
      deployment/prod-demo-payment DB_HOST=invalid-database-host
    ;;
  high-latency)
    kubectl --context "${CONTEXT}" -n "${NAMESPACE}" set env \
      deployment/prod-demo-inventory DELAY_SECONDS=4
    ;;
  readiness-failure)
    kubectl --context "${CONTEXT}" -n "${NAMESPACE}" set env \
      deployment/prod-demo-inventory FAIL_READINESS=true
    ;;
  *)
    echo "Usage: ./scripts/demo.sh <scenario>" >&2
    echo "Scenarios: healthy, db-outage, bad-config, high-latency, readiness-failure" >&2
    exit 1
    ;;
esac

echo "Applied scenario: ${SCENARIO}"
kubectl --context "${CONTEXT}" -n "${NAMESPACE}" get deployments,pods
