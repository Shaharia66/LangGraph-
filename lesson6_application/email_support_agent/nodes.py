"""All node functions of the email support workflow."""
import uuid
from typing import Literal

from langgraph.graph import END
from langgraph.types import Command, interrupt

from data import CUSTOMERS, DEFAULT_CUSTOMER, DOCS
from llm import get_llm
from state import EmailAgentState, EmailClassification

llm = get_llm()


def _text(content) -> str:
    """Gemini sometimes returns a list of blocks instead of a plain string; make it text."""
    if isinstance(content, str):
        return content
    return "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in content)


# ------------------------------------------------------------
# 1. read_email: look at the email and load the customer record
# ------------------------------------------------------------
def read_email(state: EmailAgentState) -> dict:
    print(f"[read_email] {state['email_id']} from {state['sender_email']}")
    history = CUSTOMERS.get(state["sender_email"], DEFAULT_CUSTOMER)
    return {"customer_history": history}


# ------------------------------------------------------------
# 2. classify_intent: LLM decides intent/urgency, then we route
# ------------------------------------------------------------
def classify_intent(
    state: EmailAgentState,
) -> Command[Literal["bug_tracking", "search_documentation", "write_response"]]:
    structured_llm = llm.with_structured_output(EmailClassification)

    classification_prompt = f"""
Analyze this customer email and classify it:

Email: {state['email_content']}
From: {state['sender_email']}

Provide classification, including intent, urgency, topic, and summary
"""
    classification = structured_llm.invoke(classification_prompt)
    intent = classification["intent"]
    print(f"[classify_intent] intent={intent}, urgency={classification['urgency']}")

    if intent == "bug":
        goto = ["bug_tracking", "search_documentation"]  # PARALLEL: both start together
    elif intent in ("question", "feature"):
        goto = "search_documentation"
    else:  # billing or complex: no extra lookup needed
        goto = "write_response"

    return Command(update={"classification": classification}, goto=goto)


# ------------------------------------------------------------
# 3. bug_tracking: create a ticket (simulated)
# ------------------------------------------------------------
def bug_tracking(state: EmailAgentState) -> dict:
    ticket_id = f"BUG-{uuid.uuid4().hex[:6].upper()}"
    print(f"[bug_tracking] created {ticket_id}")
    return {"ticket_id": ticket_id}


# ------------------------------------------------------------
# 4. search_documentation: find helpful docs (simulated)
# ------------------------------------------------------------
def search_documentation(state: EmailAgentState) -> dict:
    topic = state["classification"]["topic"].lower()
    text = state["email_content"].lower()
    results = [doc for keyword, doc in DOCS.items() if keyword in topic or keyword in text]
    if not results:
        results = ["No matching documentation found."]
    print(f"[search_documentation] found {len(results)} result(s)")
    return {"search_results": results}


# ------------------------------------------------------------
# 5. write_response: LLM drafts the reply, then we decide on review
# ------------------------------------------------------------
def write_response(state: EmailAgentState) -> Command[Literal["human_review", "send_reply"]]:
    classification = state["classification"]

    context = []
    if state.get("search_results"):
        context.append("Documentation:\n- " + "\n- ".join(state["search_results"]))
    if state.get("ticket_id"):
        context.append(f"A bug ticket was created. Ticket ID: {state['ticket_id']}")
    if state.get("customer_history"):
        context.append(f"Customer record: {state['customer_history']}")

    draft_prompt = f"""
Write a short, polite support reply to this customer email.

Email: {state['email_content']}
Intent: {classification['intent']}, urgency: {classification['urgency']}

{chr(10).join(context)}
"""
    draft = _text(llm.invoke(draft_prompt).content)

    needs_review = (
        classification["urgency"] in ("high", "critical")
        or classification["intent"] in ("billing", "complex")
    )
    goto = "human_review" if needs_review else "send_reply"
    print(f"[write_response] draft ready, next step: {goto}")
    return Command(update={"draft_response": draft}, goto=goto)


# ------------------------------------------------------------
# 6. human_review: pause and ask a person (interrupt)
# ------------------------------------------------------------
def human_review(state: EmailAgentState) -> Command[Literal["send_reply", "__end__"]]:
    # No risky action before interrupt(): this node runs again from the top after the resume.
    decision = interrupt({
        "from": state["sender_email"],
        "intent": state["classification"]["intent"],
        "urgency": state["classification"]["urgency"],
        "original_email": state["email_content"],
        "draft_response": state["draft_response"],
        "question": "Approve, edit, or reject this reply?",
    })

    if decision.get("approved"):
        update = {}
        if decision.get("edited_response"):
            update["draft_response"] = decision["edited_response"]
        print("[human_review] approved")
        return Command(update=update, goto="send_reply")

    print("[human_review] rejected")
    return Command(update={"reply_status": "rejected by human"}, goto=END)


# ------------------------------------------------------------
# 7. send_reply: the real action (simulated), only after approval
# ------------------------------------------------------------
def send_reply(state: EmailAgentState) -> dict:
    print(f"[send_reply] sending reply to {state['sender_email']}")
    return {"reply_status": "sent"}
