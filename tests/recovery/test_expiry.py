from helpers import plan, load_policy
from implement_planning_in_code.contract import Evidence
from implement_planning_in_code.core import ready_steps
from implement_planning_in_code.state import State, S

def test_old_test_evidence_does_not_open_the_gate():
    state = State(steps={"docs": S.COMPLETED, "tests": S.COMPLETED},
                  evidence={"tests": Evidence("e", "tests", "REL-1", "verifier", True, 0.0)})
    assert ready_steps(plan(), state, 1000.0, load_policy()) == []
