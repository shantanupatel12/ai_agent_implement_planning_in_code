"""Deterministic planning. This module plans and selects steps; it never executes them."""
from .contract import Plan, Step, StepStatus
from .evidence import valid
from .state import State

GOAL = "prepare release"

def make_plan(goal: str, plan_id: str, release_id: str, policy: dict) -> Plan | None:
    if len(goal) > policy["max_goal_chars"] or goal.strip().lower() != GOAL:
        return None
    steps = (Step("docs", "writer", "write_docs", (), "release_id", "notes"),
             Step("tests", "tester", "run_tests", (), "release_id", "test_report"),
             Step("ready", "release", "check_readiness", ("tests",), "test_report", "decision"))
    return Plan(plan_id, f"corr-{plan_id}", release_id, steps)

def ready_steps(plan: Plan, state: State, now: float, policy: dict) -> list[Step]:
    return [s for s in plan.steps
            if state.steps.get(s.step_id, StepStatus.PENDING) is StepStatus.PENDING
            and all(valid(state.evidence.get(d), d, plan.release_id, now, policy) for d in s.depends_on)]
