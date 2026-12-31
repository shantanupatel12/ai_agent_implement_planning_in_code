# Implement Planning in Code
A release agent turns a goal into a bounded plan. Readiness stays blocked until tests are verified.
Python 3.11+, no runtime dependencies, synthetic data.

## Run
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -e ".[test]"
    python -m implement_planning_in_code.runner
    python -m pytest -v
    python dashboard/app.py                             # http://127.0.0.1:8000

Expected: 9 scenarios covering completed, partial, blocked and unresolved.

## Architecture
    goal -> core.make_plan -> policy.plan_errors -> ready_steps -> worker (timeout, retry cap)
                                                        ^                |
                                                        +-- evidence <- verifier
`contract` types, `policy` plan validation, `core` planning and selection, `state` transitions,
`evidence` gate and redaction, `recovery` owners, `runner` execution.

**Invariants:** readiness needs passing, fresh, same-release test evidence; no step runs from an invalid plan;
completed steps do not run again; cost, retries, steps and revisions are capped.
**Failure modes:** bad goal, cycle, unknown dependency, wrong owner, unauthorized actor, replay, stale revision,
over budget, worker error, timeout, failed verification.

## Critical review
| Question | Answer | Proof |
|---|---|---|
| Trust boundary | `plan_errors` and the actor checks in `execute` | `test_rejections_execute_nothing` |
| Invariant | no readiness without test evidence | `test_failed_tests_block_readiness` |
| Proposal vs result | `Plan` vs `Evidence` | trace transitions |
| Something goes wrong | distinct status, owner, recovery | `recovery.py`, recovery tests |
| Confident but wrong | worker claims "passed" while the result is false | "Tests fail" scenario |
| Sufficient evidence | verifier result for this release, recent. A plan or worker claim is not | `evidence.valid` |

**Unsafe design:** let the agent mark its own steps done. It is simpler, but the plan then proves itself.
Separating verification costs extra code.
**Improvement (stretch):** evidence expiry. `reports/stretch_before.txt` shows the test failing without it;
`reports/test_output.txt` shows it passing.

## Test matrix
| Area | Cases |
|---|---|
| Contract | required fields, invalid plans, transitions |
| Primary | ordering and completion |
| Boundary | authorization, replay, stale, missing gate, revisions, repeat offer |
| Recovery | failed verification, timeout, retry cap, expired evidence |

## Limitations and residual risk
The verifier is simulated: it reads the test double's `actual` field, so it is not independent of the worker
process. State is in memory. Actor identity is trusted as given. A timed-out thread is abandoned, not stopped.
The planner supports one goal. The dashboard is local only with no login.

## Walkthrough
In the dashboard compare "Normal release" (all completed), "Tests fail" (docs done, readiness blocked) and
"Skips test gate" (plan rejected, nothing runs).

## Evidence
`traces/runs.json`, `reports/metrics.json`, `reports/test_output.txt`, `reports/defect_demo.py` and
`defect_before.txt`.
