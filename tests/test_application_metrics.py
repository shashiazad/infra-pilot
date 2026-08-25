import pytest

from app.infrastructure import application_metrics

pytestmark = pytest.mark.asyncio


async def test_metrics_use_the_requested_service(monkeypatch) -> None:
    queries: list[str] = []

    async def fake_query(query: str) -> float:
        queries.append(query)
        return 250.0 if "histogram_quantile" in query else 2.5

    monkeypatch.setattr(
        application_metrics,
        "query_prometheus",
        fake_query,
    )

    result = await application_metrics.get_http_metrics("prod-demo-inventory")

    assert result == {
        "http_5xx_rate_percent": 2.5,
        "p95_latency_ms": 250.0,
    }
    assert all("inventory_http_" in query for query in queries)
    assert all('job="prod-demo-inventory"' in query for query in queries)


async def test_unknown_service_does_not_query_prometheus(monkeypatch) -> None:
    async def unexpected_query(query: str) -> float:
        raise AssertionError(f"Unexpected query: {query}")

    monkeypatch.setattr(
        application_metrics,
        "query_prometheus",
        unexpected_query,
    )

    result = await application_metrics.get_http_metrics("unknown-service")

    assert result == {
        "http_5xx_rate_percent": None,
        "p95_latency_ms": None,
    }
