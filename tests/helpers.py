from implement_planning_in_code.contract import Plan, Step
from implement_planning_in_code.core import make_plan
from implement_planning_in_code.policy import load_policy

def plan(steps=None, pid="p1", revision=0):
    base = make_plan("prepare release", pid, "REL-1", load_policy())
    return Plan(pid, base.correlation_id, "REL-1", base.steps if steps is None else steps, revision)

def never(*_):
    raise AssertionError("step was executed")
