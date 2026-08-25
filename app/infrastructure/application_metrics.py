import asyncio
import math
from typing import TypedDict

from app.infrastructure.prometheus_client import query_prometheus


class HttpMetrics(TypedDict):
    http_5xx_rate_percent: float | None
    p95_latency_ms: float | None


SERVICE_METRICS: dict[str, tuple[str, str]] = {
    "prod-demo-checkout": ("checkout", "prod-demo-checkout"),
    "prod-demo-inventory": ("inventory", "prod-demo-inventory"),
    "prod-demo-payment": ("payment", "prod-demo-payment"),
}


def _finite_or_none(value: float | None) -> float | None:
    if value is None or not math.isfinite(value):
        return None
    return value


async def get_http_metrics(service: str) -> HttpMetrics:
    metric_config = SERVICE_METRICS.get(service)
    if metric_config is None:
        return {
            "http_5xx_rate_percent": None,
            "p95_latency_ms": None,
        }

    metric_prefix, job = metric_config
    requests_metric = f"{metric_prefix}_http_requests_total"
    latency_metric = f"{metric_prefix}_http_request_duration_seconds_bucket"

    rate_error_query = (
        f'100 * (sum(rate({requests_metric}{{job="{job}",status=~"5.."}}[5m])) '
        "or vector(0)) / clamp_min("
        f'sum(rate({requests_metric}{{job="{job}"}}[5m])), 1e-9)'
    )
    rate_latency_query = (
        "1000 * histogram_quantile(0.95, sum by (le) "
        f'(rate({latency_metric}{{job="{job}"}}[5m])))'
    )

    error_rate, latency = await asyncio.gather(
        query_prometheus(rate_error_query),
        query_prometheus(rate_latency_query),
    )
    error_rate = _finite_or_none(error_rate)
    latency = _finite_or_none(latency)

    if error_rate is None:
        error_rate = _finite_or_none(
            await query_prometheus(
                f'100 * (sum({requests_metric}{{job="{job}",status=~"5.."}}) '
                "or vector(0)) / clamp_min("
                f'sum({requests_metric}{{job="{job}"}}), 1e-9)'
            )
        )
    if latency is None:
        latency = _finite_or_none(
            await query_prometheus(
                "1000 * histogram_quantile(0.95, sum by (le) "
                f'({latency_metric}{{job="{job}"}}))'
            )
        )

    return {
        "http_5xx_rate_percent": error_rate,
        "p95_latency_ms": latency,
    }
