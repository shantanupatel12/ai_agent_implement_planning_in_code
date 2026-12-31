import pytest
from helpers import Step, plan, load_policy
from implement_planning_in_code.policy import plan_errors
from implement_planning_in_code.state import State, S

def test_required_fields():
    with pytest.raises(ValueError):
        Step("", "writer", "write_docs", (), "a", "b")

def test_bad_plans_are_rejected():
    d, t, r = plan().steps
    cycle = Step("docs", "writer", "write_docs", ("docs",), "a", "b")
    for steps, error in [((), "step_count"), ((d, d), "duplicate_step"), ((cycle,), "cycle_or_unresolvable"),
                         ((r,), "unknown_dependency"),
                         ((Step("x", "writer", "run_tests", (), "a", "b"),), "owner_not_allowed"),
                         ((Step("x", "writer", "write_docs", (), "a", "b", 7),), "over_budget")]:
        assert error in plan_errors(plan(steps), load_policy())

def test_cannot_skip_running():
    with pytest.raises(RuntimeError):
        State().move("tests", S.COMPLETED)
