from helpers import plan, never
from implement_planning_in_code.runner import execute
from implement_planning_in_code.state import State

def test_rejections_execute_nothing():
    ungated = plan().steps[2].__class__("ready", "release", "check_readiness", (), "a", "b")
    for p, kw, reason in [(plan(), {"actor": "viewer"}, "not_authorized"),
                          (plan(), {"state": State(seen_plans={"p1"})}, "duplicate_plan"),
                          (plan(), {"state": State(revision=1)}, "stale_revision"),
                          (plan((ungated,)), {}, "invalid_plan"),
                          (plan(revision=3), {}, "invalid_plan")]:
        r = execute(p, work=never, **kw)
        assert r["reason"] == reason and r["attempts"] == 0

def test_completed_step_is_not_offered_again():
    state = State()
    execute(plan(), state=state)
    from implement_planning_in_code.core import ready_steps
    from helpers import load_policy
    assert ready_steps(plan(), state, 0, load_policy()) == []
