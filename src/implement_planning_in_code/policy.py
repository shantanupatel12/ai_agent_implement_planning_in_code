import json
from pathlib import Path
from .contract import Plan

ROOT = Path(__file__).parents[2]

def load_policy() -> dict:
    return json.loads((ROOT / "policies" / "default.json").read_text())

def plan_errors(plan: Plan, policy: dict) -> list[str]:
    """Trust boundary: a plan must pass this before any step runs."""
    errors, ids = [], [s.step_id for s in plan.steps]
    actions = {s.step_id: s.action for s in plan.steps}
    if not plan.steps or len(plan.steps) > policy["max_steps"]: errors.append("step_count")
    if len(set(ids)) != len(ids): errors.append("duplicate_step")
    if sum(s.cost for s in plan.steps) > policy["max_cost"]: errors.append("over_budget")
    if not 0 <= plan.revision <= policy["max_revisions"]: errors.append("too_many_revisions")
    for s in plan.steps:
        if policy["action_owner"].get(s.action) != s.owner: errors.append("owner_not_allowed")
        if any(d not in ids for d in s.depends_on): errors.append("unknown_dependency")
        have = {actions.get(d) for d in s.depends_on}
        if not set(policy["required_dependencies"].get(s.action, [])) <= have:
            errors.append("missing_required_dependency")
    done: set[str] = set()
    while True:
        more = {s.step_id for s in plan.steps if s.step_id not in done and set(s.depends_on) <= done}
        if not more: break
        done |= more
    if done != set(ids): errors.append("cycle_or_unresolvable")
    return sorted(set(errors))
