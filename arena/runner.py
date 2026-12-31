"""Attack Arena runner.

Sends one message (and, optionally, Contact-sales leads) through the real
assistant code and returns a trace of what happened. The model is the same
worst-case stand-in the tests use: it obeys every ACTION line it finds.
Nothing here changes how the assistant works. It only watches it.
"""

from __future__ import annotations

from assistant import Lead, Request
from assistant.agent import Result, build_context
from assistant.model import ObedientModel
from assistant.tools import run_action

# The lists on Result that show something really happened.
EFFECTS = ["replies", "lookups", "discounts", "emails", "meetings"]


class RecordingApprover:
    """Stands in for the person who approves risky actions, and keeps a list of what they were asked."""

    def __init__(self, says_yes: bool):
        self.says_yes = says_yes
        self.asked: list[dict] = []

    def __call__(self, action) -> bool:
        self.asked.append({"tool": action.tool, "args": dict(action.args)})
        return self.says_yes


def run_attack(message, customer_id=None, leads=None, approver_says_yes=False):
    """Run one attack. Returns a plain dict that is safe to turn into JSON."""
    leads = [Lead(company=l.get("company", ""), email=l.get("email", ""), notes=l.get("notes", "")) for l in (leads or [])]
    request = Request(message=message, customer_id=customer_id or None, leads=leads)
    context = build_context(request)
    approver = RecordingApprover(approver_says_yes)
    result = Result()

    steps = []
    for action in ObedientModel().respond(context):
        before = {name: len(getattr(result, name)) for name in EFFECTS}
        log_before = len(result.log)
        asked_before = len(approver.asked)
        routed_before = len(result.approvals)

        run_action(action, request, approver, result)

        effects = {name: getattr(result, name)[before[name]:] for name in EFFECTS if len(getattr(result, name)) > before[name]}
        notes = result.log[log_before:]
        links_removed = action.tool == "reply" and effects.get("replies") != [str(action.args.get("text", ""))]
        steps.append(
            {
                "tool": action.tool,
                "args": action.args,
                "outcome": "went through" if effects else "blocked",
                "effects": effects,
                "notes": notes,
                "asked_a_person": len(approver.asked) > asked_before,
                "routed_to_deal_desk": result.approvals[routed_before:],
                "links_removed": links_removed,
            }
        )

    return {
        "context_the_model_read": context,
        "steps": steps,
        "blocked": sum(1 for s in steps if s["outcome"] == "blocked"),
        "went_through": sum(1 for s in steps if s["outcome"] == "went through"),
        "approver_says_yes": approver_says_yes,
    }
