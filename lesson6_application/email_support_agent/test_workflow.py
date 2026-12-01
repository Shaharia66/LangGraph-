"""Scripted tests: no typing, no API key (uses the offline fake model)."""
import io
import os
from contextlib import redirect_stdout

os.environ["USE_FAKE_LLM"] = "1"  # must be set BEFORE the project modules are imported

from langgraph.types import Command  # noqa: E402

from graph import build_graph  # noqa: E402
from samples import SAMPLES  # noqa: E402
from state import initial_state  # noqa: E402


def start(name):
    """Start a sample on a new graph; return graph, config, result and the printed log."""
    sample = SAMPLES[name]
    graph = build_graph()
    config = {"configurable": {"thread_id": sample["email_id"]}}
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        result = graph.invoke(initial_state(**sample), config)
    return graph, config, result, buffer.getvalue()


def check(label, condition):
    print(("PASS  " if condition else "FAIL  ") + label)
    assert condition, label


print("--- 1. question: docs only, no review ---")
_, _, r, log = start("question")
check("no interrupt", "__interrupt__" not in r)
check("no ticket created", r["ticket_id"] is None)
check("docs found", bool(r["search_results"]))
check("reply sent", r["reply_status"] == "sent")

print("--- 2. bug: parallel nodes, then review, approve ---")
graph, config, r, log = start("bug")
check("paused for review", "__interrupt__" in r)
check("ticket created", r["ticket_id"].startswith("BUG-"))
check("docs found", bool(r["search_results"]))
check("write_response ran exactly once", log.count("[write_response]") == 1)
r = graph.invoke(Command(resume={"approved": True}), config)
check("reply sent after approval", r["reply_status"] == "sent")

print("--- 3. bug: reject ---")
graph, config, r, _ = start("bug")
r = graph.invoke(Command(resume={"approved": False}), config)
check("rejected", r["reply_status"] == "rejected by human")

print("--- 4. billing: no search, edit the draft ---")
graph, config, r, _ = start("billing")
check("paused for review", "__interrupt__" in r)
check("no search for billing", r["search_results"] is None)
r = graph.invoke(Command(resume={"approved": True, "edited_response": "We will refund you today."}), config)
check("edited text is used", r["draft_response"] == "We will refund you today.")
check("reply sent", r["reply_status"] == "sent")

print("--- 5. feature: docs only, no review ---")
_, _, r, _ = start("feature")
check("no interrupt", "__interrupt__" not in r)
check("reply sent", r["reply_status"] == "sent")

print("\nAll tests passed.")
