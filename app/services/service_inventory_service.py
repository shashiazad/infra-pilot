import asyncio
from typing import Any

from app.infrastructure.application_metrics import get_http_metrics
from app.infrastructure.kubernetes_client import (
    get_apps_api,
    get_core_api,
    get_custom_objects_api,
)
from app.schemas.service import PodSnapshot, ServiceSnapshot


class ServiceInventoryService:
    async def list_services(
        self,
        namespace: str,
    ) -> list[ServiceSnapshot]:
        return await asyncio.to_thread(self._kubernetes_snapshot, namespace)

    def _kubernetes_snapshot(
        self,
        namespace: str,
    ) -> list[ServiceSnapshot]:
        apps_api = get_apps_api()
        core_api = get_core_api()
        metrics_api = get_custom_objects_api()
        deployments = apps_api.list_namespaced_deployment(namespace).items
        pods = core_api.list_namespaced_pod(namespace).items
        try:
            metrics_payload: dict[str, Any] = metrics_api.list_namespaced_custom_object(
                group="metrics.k8s.io",
                version="v1beta1",
                namespace=namespace,
                plural="pods",
            )
        except Exception:
            metrics_payload = {"items": []}
        metrics_by_pod = {
            item["metadata"]["name"]: item for item in metrics_payload.get("items", [])
        }
        try:
            warning_events = core_api.list_namespaced_event(
                namespace,
                field_selector="type=Warning",
            ).items
        except Exception:
            warning_events = []

        snapshots: list[ServiceSnapshot] = []
        for deployment in deployments:
            name = deployment.metadata.name
            selector = deployment.spec.selector.match_labels or {}
            selected_pods = [
                pod
                for pod in pods
                if all(
                    (pod.metadata.labels or {}).get(key) == value
                    for key, value in selector.items()
                )
            ]
            pod_snapshots = []
            for pod in selected_pods:
                statuses = pod.status.container_statuses or []
                pod_metrics = metrics_by_pod.get(pod.metadata.name, {})
                usage = [
                    container.get("usage", {})
                    for container in pod_metrics.get("containers", [])
                ]
                pod_snapshots.append(
                    PodSnapshot(
                        name=pod.metadata.name,
                        phase=pod.status.phase or "Unknown",
                        ready=bool(statuses) and all(item.ready for item in statuses),
                        restarts=sum(item.restart_count for item in statuses),
                        cpu=", ".join(filter(None, (item.get("cpu") for item in usage)))
                        or None,
                        memory=", ".join(
                            filter(None, (item.get("memory") for item in usage))
                        )
                        or None,
                    )
                )
            desired = deployment.spec.replicas or 0
            ready = deployment.status.ready_replicas or 0
            available = deployment.status.available_replicas or 0
            warnings = [
                event.message
                for event in warning_events
                if event.involved_object.name == name
                or any(event.involved_object.name == pod.name for pod in pod_snapshots)
            ][-5:]
            healthy = desired > 0 and ready == desired and available == desired
            snapshots.append(
                ServiceSnapshot(
                    service=name,
                    namespace=namespace,
                    health="HEALTHY" if healthy else "DEGRADED",
                    desired_replicas=desired,
                    ready_replicas=ready,
                    available_replicas=available,
                    restarts=sum(pod.restarts for pod in pod_snapshots),
                    cpu=" · ".join(filter(None, (pod.cpu for pod in pod_snapshots)))
                    or None,
                    memory=" · ".join(
                        filter(None, (pod.memory for pod in pod_snapshots))
                    )
                    or None,
                    deployment_status=f"{available}/{desired} available",
                    pods=pod_snapshots,
                    recent_warnings=warnings,
                )
            )
        return snapshots

    async def add_application_metrics(
        self,
        services: list[ServiceSnapshot],
    ) -> list[ServiceSnapshot]:
        if not services:
            return services
        metrics = await asyncio.gather(
            *(get_http_metrics(service.service) for service in services),
            return_exceptions=True,
        )
        for service, service_metrics in zip(services, metrics, strict=True):
            if isinstance(service_metrics, BaseException):
                continue
            service.http_5xx_rate_percent = service_metrics["http_5xx_rate_percent"]
            service.p95_latency_ms = service_metrics["p95_latency_ms"]
        return services
