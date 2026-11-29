# ============================================================
# 1. IMPORTS
# ============================================================
from typing import Literal, TypedDict                # Literal is used for the Command type hint
from langgraph.graph import END, START, StateGraph   # Entry/exit points and the graph builder
from langgraph.types import Command, interrupt       # Command routes; interrupt pauses
from langgraph.checkpoint.memory import InMemorySaver  # The checkpointer: required for pausing

# ============================================================
# 2. DEFINE THE STATE
# ============================================================
class State(TypedDict):                              # The shared whiteboard (no reducers: each key is simply replaced)
    message: str                                     # The action we want to perform
    status: str                                      # Where we are: drafted, done, or cancelled

# ============================================================
# 3. DEFINE THE NODES
# ============================================================
def write_draft(state: State):                       # Step 1: prepare the action (nothing risky yet)
    return {"message": "Transfer $500 to account 123", "status": "drafted"}  # Save the draft in the State

def approval(state: State) -> Command[Literal["execute", "cancel"]]:  # Step 2: ask a human; the hint lists both destinations
    decision = interrupt({                           # PAUSE and send a DICTIONARY (not just text) to the outside world
        "question": "Approve this action?",          # What we ask the human
        "action": state["message"],                  # What the human is being asked to approve
    })                                               # After resume, "decision" holds the human's answer
    if decision == "yes":                            # If the human approved...
        return Command(goto="execute")               # ...go to the node that does the real work
    return Command(goto="cancel")                    # Otherwise go to the cancel node

def execute(state: State):                           # Step 3a: the risky action (runs ONLY after approval, and only once)
    return {"status": "DONE: " + state["message"]}   # Record that the action was done

def cancel(state: State):                            # Step 3b: the safe path
    return {"status": "CANCELLED"}                   # Record that nothing was done

# ============================================================
# 4. BUILD THE GRAPH WITH MEMORY
# ============================================================
builder = StateGraph(State)                          # Create the builder
builder.add_node("write_draft", write_draft)         # Register the draft node
builder.add_node("approval", approval)               # Register the approval node
builder.add_node("execute", execute)                 # Register the action node
builder.add_node("cancel", cancel)                   # Register the cancel node
builder.add_edge(START, "write_draft")               # Begin by writing the draft
builder.add_edge("write_draft", "approval")          # Then ask for approval
builder.add_edge("execute", END)                     # After the action, finish
builder.add_edge("cancel", END)                      # After cancelling, finish
graph = builder.compile(checkpointer=InMemorySaver())  # Compile WITH a checkpointer

# ============================================================
# 5. RUN BOTH ANSWERS
# ============================================================
print("--- Run 1: human says yes ---")               # Section label
t1 = {"configurable": {"thread_id": "1"}}            # Thread 1
paused = graph.invoke({"message": "", "status": "new"}, t1)  # Start the graph; it pauses at "approval"
print("paused with:", paused["__interrupt__"][-1].value)  # The dictionary we passed to interrupt(...)
print("status while paused:", paused["status"])      # Still "drafted": the action has NOT happened yet
print(graph.invoke(Command(resume="yes"), t1))       # Resume with "yes": execute runs

print("--- Run 2: human says no ---")                # Section label
t2 = {"configurable": {"thread_id": "2"}}            # Thread 2 (a separate request)
graph.invoke({"message": "", "status": "new"}, t2)   # Start and pause again
print(graph.invoke(Command(resume="no"), t2))        # Resume with "no": cancel runs

# ============================================================
# 6. OUTPUT (checked by running it)
# ============================================================
# --- Run 1: human says yes ---
# paused with: {'question': 'Approve this action?', 'action': 'Transfer $500 to account 123'}
# status while paused: drafted
# {'message': 'Transfer $500 to account 123', 'status': 'DONE: Transfer $500 to account 123'}
# --- Run 2: human says no ---
# {'message': 'Transfer $500 to account 123', 'status': 'CANCELLED'}
