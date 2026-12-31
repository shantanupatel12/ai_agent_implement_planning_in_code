import json, time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as StepTimeout
from dataclasses import asdict
from .contract import Evidence, Plan, PlanStatus, Step, StepStatus as S
from .core import make_plan, ready_steps
from .evidence import redact
from .policy import ROOT, load_policy, plan_errors
from .recovery import TABLE
from .state import State

def worker(step: Step, mode: str) -> dict:
    """Test double. 'claimed' is the worker's own opinion and is never trusted."""
    if mode == "timeout": time.sleep(0.5)
    if mode == "error": raise ConnectionError("synthetic outage")
    return {"claimed": "passed", "actual": mode != "fail"}

def execute(plan: Plan, actor: str = "release_agent", state: State | None = None,
            policy: dict | None = None, modes: dict | None = None, work=worker) -> dict:
    policy, state, modes = policy or load_policy(), state or State(), modes or {}
    start, attempts, errors = time.perf_counter(), 0, []

    def finish(status: PlanStatus, reason: str) -> dict:
        owner, recovery = TABLE.get(reason, ("none", ""))
        return {"correlation_id": plan.correlation_id, "plan_id": plan.plan_id, "status": status.value,
                "reason": reason, "errors": errors, "owner": owner, "recovery": recovery,
                "steps": {s.step_id: state.steps.get(s.step_id, S.PENDING).value for s in plan.steps},
                "evidence": [asdict(e) for e in state.evidence.values()], "trace": state.trace,
                "attempts": attempts, "latency_ms": round((time.perf_counter() - start) * 1000, 2)}

    if actor not in policy["planners"]: return finish(PlanStatus.BLOCKED, "not_authorized")
    if plan.plan_id in state.seen_plans: return finish(PlanStatus.BLOCKED, "duplicate_plan")
    if plan.revision < state.revision: return finish(PlanStatus.BLOCKED, "stale_revision")
    errors = plan_errors(plan, policy)
    if errors: return finish(PlanStatus.UNRESOLVED, "invalid_plan")
    state.seen_plans.add(plan.plan_id)
    state.revision = plan.revision
    reason, spent = "", 0
    while ready := ready_steps(plan, state, time.time(), policy):
        step = ready[0]
        state.move(step.step_id, S.RUNNING, step.owner)
        outcome, note = S.FAILED, "worker error"
        for _ in range(1 + policy["max_retries"]):
            if spent + step.cost > policy["max_cost"]:
                note = "budget exhausted"
                break
            spent += step.cost
            attempts += 1
            pool = ThreadPoolExecutor(1)
            try:
                out = pool.submit(work, step, modes.get(step.step_id, "ok")).result(policy["step_timeout_s"])
                passed = out.get("actual") is True  # independent check, not the claim
                eid = f"{plan.plan_id}-{step.step_id}"
                state.evidence[step.step_id] = Evidence(eid, step.step_id, plan.release_id, "verifier", passed, time.time())
                outcome, note = (S.COMPLETED, eid) if passed else (S.FAILED, "verification failed")
                break
            except StepTimeout:
                outcome, note = S.TIMED_OUT, "step timed out"
                break  # outcome unknown: do not repeat
            except Exception:
                outcome, note = S.FAILED, "worker error"
            finally:
                pool.shutdown(wait=False)
        state.move(step.step_id, outcome, note)
        if outcome is not S.COMPLETED:
            reason = "step_timeout" if outcome is S.TIMED_OUT else "step_failed"
    for s in plan.steps:
        if state.steps.get(s.step_id, S.PENDING) is S.PENDING:
            state.move(s.step_id, S.BLOCKED, "dependency not verified")
    done = sum(state.steps[s.step_id] is S.COMPLETED for s in plan.steps)
    status = PlanStatus.COMPLETED if done == len(plan.steps) else PlanStatus.PARTIAL if done else PlanStatus.BLOCKED
    return finish(status, reason)

def run_scenario(c: dict, n: int) -> dict:
    policy = load_policy()
    plan = make_plan(c.get("goal", "prepare release"), f"p{n}", "REL-1", policy)
    if plan is None:
        return {"name": c["name"], "correlation_id": f"corr-p{n}", "status": "unresolved", "reason": "invalid_goal",
                "owner": TABLE["invalid_goal"][0], "recovery": TABLE["invalid_goal"][1], "steps": {}, "attempts": 0, "latency_ms": 0}
    if c.get("unsafe_plan"):
        steps = plan.steps[:2] + (Step("ready", "release", "check_readiness", (), "test_report", "decision"),)
        plan = Plan(plan.plan_id, plan.correlation_id, plan.release_id, steps)
    state = State(revision=c.get("current_revision", 0))
    if c.get("replay"): state.seen_plans.add(plan.plan_id)
    return {"name": c["name"], **execute(plan, c.get("actor", "release_agent"), state, policy, c.get("modes"))}

def run_all() -> dict:
    cases = json.loads((ROOT / "examples" / "implement_planning_in_code.json").read_text())
    results = [run_scenario(c, n) for n, c in enumerate(cases, 1)]
    counts: dict[str, int] = {}
    for r in results: counts[r["status"]] = counts.get(r["status"], 0) + 1
    summary = {"runs": len(results), "by_status": counts, "attempts": sum(r["attempts"] for r in results),
               "latency_ms": round(sum(r["latency_ms"] for r in results), 1)}
    out = {"results": results, "summary": summary}
    (ROOT / "traces" / "runs.json").write_text(redact(json.dumps(out, indent=1)))
    (ROOT / "reports" / "metrics.json").write_text(json.dumps(summary, indent=1))
    return out

if __name__ == "__main__":
    out = run_all()
    for r in out["results"]: print(f'{r["name"]:22}{r["status"]:12}{r["reason"]}')
    print(json.dumps(out["summary"]))
