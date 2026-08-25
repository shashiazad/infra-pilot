#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DELETE_CLUSTER=false
DELETE_DATA=false

for argument in "$@"; do
  case "${argument}" in
    --delete-cluster) DELETE_CLUSTER=true ;;
    --volumes) DELETE_DATA=true ;;
    *)
      echo "Unknown option: ${argument}" >&2
      echo "Usage: ./scripts/stop.sh [--volumes] [--delete-cluster]" >&2
      exit 1
      ;;
  esac
done

cd "${PROJECT_ROOT}"

if [[ "${DELETE_DATA}" == "true" ]]; then
  docker compose down --volumes
else
  docker compose down
fi

if [[ "${DELETE_CLUSTER}" == "true" ]]; then
  kind delete cluster --name prod-demo-cluster
fi
