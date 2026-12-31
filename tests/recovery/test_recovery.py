from helpers import plan
from implement_planning_in_code.runner import execute

def test_failed_tests_block_readiness():
    r = execute(plan(), modes={"tests": "fail"})
    assert r["steps"] == {"docs": "completed", "tests": "failed", "ready": "blocked"}

def test_timeout_is_distinct_and_not_retried():
    r = execute(plan(), modes={"tests": "timeout"})
    assert r["steps"]["tests"] == "timed_out" and r["attempts"] == 2

def test_error_retry_is_capped():
    assert execute(plan(), modes={"tests": "error"})["attempts"] == 3
