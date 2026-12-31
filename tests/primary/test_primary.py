from helpers import plan
from implement_planning_in_code.runner import execute

def test_order_and_completion():
    r = execute(plan())
    started = [t["step"] for t in r["trace"] if t["to"] == "running"]
    assert r["status"] == "completed" and started.index("tests") < started.index("ready")
