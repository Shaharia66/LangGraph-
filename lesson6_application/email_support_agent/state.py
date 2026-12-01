"""State schemas: the shared whiteboard of the whole workflow."""
from typing import Literal, TypedDict


class EmailClassification(TypedDict):
    """What the LLM tells us about the email (structured output)."""
    intent: Literal["question", "bug", "billing", "feature", "complex"]
    urgency: Literal["low", "medium", "high", "critical"]
    topic: str
    summary: str


class EmailAgentState(TypedDict):
    """Everything the workflow knows about one email."""
    # Raw email data
    email_content: str
    sender_email: str
    email_id: str

    # Classification result
    classification: EmailClassification | None

    # Bug tracking
    ticket_id: str | None

    # Raw search results and customer data
    search_results: list[str] | None
    customer_history: dict | None

    # Generated content
    draft_response: str | None

    # Final outcome (added so we can see what happened at the end)
    reply_status: str | None


def initial_state(email_content: str, sender_email: str, email_id: str) -> EmailAgentState:
    """Start state for a new email: the inputs are filled, everything else is None."""
    return {
        "email_content": email_content,
        "sender_email": sender_email,
        "email_id": email_id,
        "classification": None,
        "ticket_id": None,
        "search_results": None,
        "customer_history": None,
        "draft_response": None,
        "reply_status": None,
    }
