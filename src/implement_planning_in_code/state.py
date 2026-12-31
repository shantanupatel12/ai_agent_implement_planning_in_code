from dataclasses import dataclass, field
from .contract import Evidence, StepStatus as S

ALLOWED = {S.PENDING: {S.RUNNING, S.BLOCKED}, S.RUNNING: {S.COMPLETED, S.FAILED, S.TIMED_OUT}}

@dataclass
class State:
    steps: dict[str, S] = field(default_factory=dict)
    evidence: dict[str, Evidence] = field(default_factory=dict)
    seen_plans: set[str] = field(default_factory=set)
    revision: int = 0
    trace: list[dict] = field(default_factory=list)

    def move(self, step_id: str, new: S, note: str = "") -> None:
        old = self.steps.get(step_id, S.PENDING)
        if new not in ALLOWED.get(old, set()):
            raise RuntimeError(f"illegal transition {old.value} -> {new.value}")
        self.steps[step_id] = new
        self.trace.append({"step": step_id, "from": old.value, "to": new.value, "note": note})
