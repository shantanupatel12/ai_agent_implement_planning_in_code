from dataclasses import dataclass
from enum import Enum

class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMED_OUT = "timed_out"
    BLOCKED = "blocked"

class PlanStatus(str, Enum):
    COMPLETED = "completed"
    PARTIAL = "partial"
    BLOCKED = "blocked"
    UNRESOLVED = "unresolved"

@dataclass(frozen=True)
class Step:
    step_id: str
    owner: str
    action: str
    depends_on: tuple[str, ...]
    input_key: str
    output_key: str
    cost: int = 1

    def __post_init__(self):
        for name in ("step_id", "owner", "action", "input_key", "output_key"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} is required")
        if self.cost < 1:
            raise ValueError("cost must be positive")

@dataclass(frozen=True)
class Plan:
    """A proposal. Nothing here proves that any step happened."""
    plan_id: str
    correlation_id: str
    release_id: str
    steps: tuple[Step, ...]
    revision: int = 0

@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    step_id: str
    release_id: str
    source: str
    passed: bool
    produced_at: float
