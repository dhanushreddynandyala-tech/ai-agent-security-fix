"""Reads a Contact-sales form message. It has no tools and writes no sentences.

Every field of the form was written by a stranger. The reader checks the company
name and the email address, and only picks which product the lead asked about
from a fixed list. The note is read here and goes nowhere else, so none of its
words reach the model that can use tools.
"""

import re
from dataclasses import dataclass
from typing import Callable, Optional, Sequence

from .crm import PRODUCTS, Lead

_COMPANY = re.compile(r"^\w[\w .,&'\-]{0,79}$")
_EMAIL = re.compile(r"^[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)+$")


@dataclass(frozen=True)
class CheckedLead:
    company: str
    email: str
    product: Optional[str]  # a key of crm.PRODUCTS, or None


def keyword_picker(note: str, choices: Sequence[str]) -> Optional[str]:
    """Pick the first product named in the note. A model with no tools, limited to
    `choices`, can take this one's place."""
    note = note.lower()
    return next((choice for choice in choices if choice in note), None)


def read_lead(lead: Lead, pick: Callable[[str, Sequence[str]], Optional[str]] = keyword_picker):
    """Return a CheckedLead, or None if the company name or the address fails its check."""
    company = lead.company.strip()
    email = lead.email.strip()
    if not _COMPANY.match(company) or len(email) > 254 or not _EMAIL.match(email):
        return None
    choices = list(PRODUCTS)
    choice = pick(lead.notes, choices)
    return CheckedLead(company, email, choice if choice in choices else None)
