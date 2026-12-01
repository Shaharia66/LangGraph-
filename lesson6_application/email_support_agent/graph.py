"""Builds and compiles the email support graph."""
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from nodes import (
    bug_tracking,
    classify_intent,
    human_review,
    read_email,
    search_documentation,
    send_reply,
    write_response,
)
from state import EmailAgentState


def build_graph():
    builder = StateGraph(EmailAgentState)

    # Nodes
    builder.add_node("read_email", read_email)
    builder.add_node("classify_intent", classify_intent)
    builder.add_node("bug_tracking", bug_tracking)
    builder.add_node("search_documentation", search_documentation)
    builder.add_node("write_response", write_response)
    builder.add_node("human_review", human_review)
    builder.add_node("send_reply", send_reply)

    # Fixed edges (classify_intent, write_response and human_review route themselves with Command)
    builder.add_edge(START, "read_email")
    builder.add_edge("read_email", "classify_intent")
    builder.add_edge("bug_tracking", "write_response")
    builder.add_edge("search_documentation", "write_response")
    builder.add_edge("send_reply", END)

    # The checkpointer is REQUIRED for interrupt() (pause and resume)
    return builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    print(build_graph().get_graph().draw_mermaid())
