"""Fake data that stands in for real systems (documentation search and customer database)."""

# keyword -> documentation snippet
DOCS = {
    "password": "Docs: To reset your password, open Settings > Security > Reset password.",
    "export": "Docs: Reports can be exported as CSV or PDF from the Reports page.",
    "report": "Docs: Large reports are generated in the background and can take a few minutes.",
    "dark mode": "Docs: Upcoming features are listed on the public roadmap page.",
}

# sender email -> customer record
CUSTOMERS = {
    "alice@acme.com": {"tier": "premium", "previous_tickets": 3},
    "bob@example.com": {"tier": "standard", "previous_tickets": 0},
    "carol@example.com": {"tier": "standard", "previous_tickets": 1},
    "dave@example.com": {"tier": "standard", "previous_tickets": 0},
}

DEFAULT_CUSTOMER = {"tier": "standard", "previous_tickets": 0}
