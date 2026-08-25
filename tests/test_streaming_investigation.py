import uuid
from types import SimpleNamespace

import pytest

from app.services import investigation_service
from app.services.investigation_service import InvestigationService


class FakeIncidentRepository:
    def __init__(self, incident) -> None:
        self.incident = incident

    async def get_by_id(self, incident_id):
        return self.incident


class FakeInvestigationRepository:
    def __init__(self, run) -> None:
        self.run = run
        self.saved_evidence: list[dict] = []
        self.completed_result: dict | None = None
        self.failed_result: dict | None = None

    async def create_run(self, incident_id):
        return self.run

    async def save_evidence(self, run_id, evidence):
        self.saved_evidence.extend(evidence)

    async def complete_run(self, run, result):
        self.completed_result = result
        return run

    async def fail_run(self, run, result=None):
        self.failed_result = result


class StreamingGraph:
    async def astream(self, initial_state, stream_mode):
        assert stream_mode == ["updates", "values"]
        yield "values", initial_state
        yield "updates", {"classify": {}}
        yield (
            "values",
            {
                **initial_state,
                "classification": {
                    "category": "DATABASE",
                    "priority": "HIGH",
                },
                "investigation_plan": ["Inspect database errors"],
                "evidence": [
                    {
                        "tool": "get_service_logs",
                        "status": "SUCCESS",
                        "finding": {"message": "connection refused"},
                    }
                ],
                "analysis": {
                    "summary": "Payment cannot reach its database.",
                    "confirmed_facts": ["Connection refused is present in logs."],
                    "possible_causes": ["The database is unavailable."],
                    "recommended_checks": ["Check the database deployment."],
                    "confidence": 0.9,
                },
                "remediation_proposal": {
                    "action": "NO_SAFE_REMEDIATION",
                    "reason": "Restore the dependency before restarting payment.",
                    "target_service": "prod-demo-payment",
                    "risk": "LOW",
                    "commands": [],
                    "requires_approval": False,
                },
                "tool_iterations": 1,
            },
        )


@pytest.mark.asyncio
async def test_streaming_investigation_is_persisted(monkeypatch) -> None:
    incident_id = uuid.uuid4()
    incident = SimpleNamespace(
        id=incident_id,
        title="Payment database outage",
        description="Checkout requests are failing.",
        service="prod-demo-payment",
        severity="SEV-2",
        status="OPEN",
    )
    run = SimpleNamespace(id=uuid.uuid4())
    repository = FakeInvestigationRepository(run)
    service = InvestigationService(SimpleNamespace())
    service.incident_repository = FakeIncidentRepository(incident)
    service.investigation_repository = repository

    async def fake_build_graph(session, provider):
        return StreamingGraph()

    monkeypatch.setattr(
        investigation_service,
        "build_investigation_graph",
        fake_build_graph,
    )

    events = [event async for event in service.stream_investigation(incident_id)]

    assert [event["event"] for event in events] == [
        "investigation_started",
        "classification_completed",
        "investigation_completed",
    ]
    assert repository.saved_evidence == [
        {
            "tool": "get_service_logs",
            "status": "SUCCESS",
            "finding": {"message": "connection refused"},
        }
    ]
    assert repository.completed_result is not None
    assert repository.completed_result["tool_iterations"] == 1
    assert repository.failed_result is None
