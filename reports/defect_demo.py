"""Intentionally failing: the reference pattern offers an already completed step again."""
TASKS = {"docs": [], "tests": [], "ready": ["tests"]}
got = [n for n, deps in TASKS.items() if set(deps) <= {"tests"}]
assert "tests" not in got, f"DEFECT: completed step offered again: {got}"
