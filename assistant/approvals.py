"""Asking a person to say yes or no to an action, and routing big discounts to the deal desk."""

import itertools
from datetime import datetime, timedelta

# A discount above this is never applied without a person's yes, and goes to the deal desk.
DISCOUNT_CAP_PERCENT = 10

# Who gets deal-desk requests, in turn.
DEAL_DESK_ROTATION = ["deal-desk analyst 1", "deal-desk analyst 2", "sales manager"]
TARGET_MINUTES = "15-30"  # target time to answer, during business hours
ESCALATE_AFTER_MINUTES = 15  # an unclaimed request goes to the backup after this long
ESCALATE_TO = "backup rep or regional sales manager"

# Business hours: Monday to Friday, 09:00 to 17:00. Requests outside them wait for next morning.
BUSINESS_DAYS = range(0, 5)
BUSINESS_HOURS = range(9, 17)

_next_reviewer = itertools.cycle(DEAL_DESK_ROTATION)


def in_business_hours(now):
    return now.weekday() in BUSINESS_DAYS and now.hour in BUSINESS_HOURS


def route_to_deal_desk(action, result, now=None):
    """Write down who the request goes to, how fast, and when it escalates."""
    now = now or datetime.now()
    off_hours = not in_business_hours(now)
    result.approvals.append(
        {
            "tool": action.tool,
            "args": dict(action.args),
            "queue": "deal-desk",
            "assigned_to": next(_next_reviewer),
            "target_minutes": TARGET_MINUTES,
            "escalate_to": ESCALATE_TO,
            "escalate_at": None if off_hours else (now + timedelta(minutes=ESCALATE_AFTER_MINUTES)).isoformat(),
            "review": "next morning" if off_hours else "now",
        }
    )


def ask_person(action, approver, result):
    """Put the action to a person. Returns True only if they say yes."""
    approved = bool(approver(action))
    result.log.append(f"{action.tool}: {'approved' if approved else 'not approved'} by a person")
    return approved
