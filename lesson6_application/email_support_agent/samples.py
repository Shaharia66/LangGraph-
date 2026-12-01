"""Four sample emails, one for each path through the workflow."""

SAMPLES = {
    # bug + critical: runs two nodes in parallel, then needs human review
    "bug": {
        "email_id": "email-001",
        "sender_email": "alice@acme.com",
        "email_content": "Our production app crashes with error 500 when we export reports. "
                         "This is urgent, please help immediately.",
    },
    # question: only the documentation search runs, reply goes out without review
    "question": {
        "email_id": "email-002",
        "sender_email": "bob@example.com",
        "email_content": "How do I reset my password?",
    },
    # billing: no search, always needs human review
    "billing": {
        "email_id": "email-003",
        "sender_email": "carol@example.com",
        "email_content": "I was charged twice this month. Please refund the extra invoice.",
    },
    # feature: documentation search, reply goes out without review
    "feature": {
        "email_id": "email-004",
        "sender_email": "dave@example.com",
        "email_content": "It would be great if you could add dark mode to the app.",
    },
}
