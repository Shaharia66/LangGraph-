"""Run one sample email through the workflow. Usage: python main.py [bug|question|billing|feature]"""
import sys

from langgraph.types import Command

from graph import build_graph
from samples import SAMPLES
from state import initial_state


def ask_human(info: dict) -> dict:
    """Show the review request in the terminal and turn the answer into a resume value."""
    print("\n=== HUMAN REVIEW NEEDED ===")
    print(f"From:    {info['from']}")
    print(f"Intent:  {info['intent']}   Urgency: {info['urgency']}")
    print(f"Email:   {info['original_email']}")
    print("\nDraft reply:")
    print(info["draft_response"])

    choice = input("\nYour decision (approve / edit / reject): ").strip().lower()
    if choice == "approve":
        return {"approved": True}
    if choice == "edit":
        new_text = input("Type the new reply (one line): ")
        return {"approved": True, "edited_response": new_text}
    return {"approved": False}


def run(name: str) -> None:
    sample = SAMPLES[name]
    graph = build_graph()
    config = {"configurable": {"thread_id": sample["email_id"]}}  # one thread per email

    print(f"\n##### Sample: {name} #####")
    result = graph.invoke(initial_state(**sample), config)

    while "__interrupt__" in result:  # the graph paused for a human
        decision = ask_human(result["__interrupt__"][-1].value)
        result = graph.invoke(Command(resume=decision), config)

    print("\n=== FINAL ===")
    print("status:", result["reply_status"])
    print("reply :", result["draft_response"])


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "bug"
    if name not in SAMPLES:
        print("Choose one of:", ", ".join(SAMPLES))
        sys.exit(1)
    run(name)
