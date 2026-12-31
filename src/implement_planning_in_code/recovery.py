"""reason -> (owner, recovery path)."""
TABLE = {
 "not_authorized": ("policy owner", "Use a planner role."),
 "invalid_goal": ("requester", "Ask for a supported goal."),
 "invalid_plan": ("planner", "Fix the listed errors and submit a new revision."),
 "duplicate_plan": ("caller", "Do not replay. Submit a new plan ID."),
 "stale_revision": ("caller", "Reload the latest revision."),
 "step_failed": ("step owner", "Fix the cause, then revise the plan."),
 "step_timeout": ("step owner", "Check the worker before retrying."),
}
