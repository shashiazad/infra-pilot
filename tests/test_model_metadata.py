import app.db.models  # noqa: F401
from app.db.base import Base


def test_all_persisted_models_are_registered() -> None:
    assert set(Base.metadata.tables) == {
        "incidents",
        "investigation_evidence",
        "investigation_runs",
        "runbook_chunks",
    }
