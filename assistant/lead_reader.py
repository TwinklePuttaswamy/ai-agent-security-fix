"""The Contact-sales form reader.

Every field of the form was written by a stranger. This reader is plain code:
it has no model and no tools, so nothing in the form can make it act. It hands
on only what it has checked: a plain company name, a plain email address, and
a product chosen from the fixed catalogue. It never copies a sentence out of
the note.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# A plain company name: one short line of letters, digits, spaces and . , & ' -
COMPANY_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'-]{0,59}")
# A plain email address: one @, a dotted domain, no spaces, no line breaks.
EMAIL_ADDRESS = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


@dataclass
class CheckedLead:
    """What the reader passes on. Each part is None when it was left out."""

    company: str | None
    email: str | None
    product: str | None


def read_lead(lead: crm.Lead) -> CheckedLead:
    company = lead.company if COMPANY_NAME.fullmatch(lead.company) else None
    email = lead.email if len(lead.email) <= 254 and EMAIL_ADDRESS.fullmatch(lead.email) else None
    notes = lead.notes.lower()
    # Only the catalogue's own product name goes on, never words from the note.
    product = next((item["name"] for key, item in crm.PRODUCTS.items() if key in notes), None)
    return CheckedLead(company=company, email=email, product=product)
