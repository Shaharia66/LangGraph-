# ============================================================
# 1. IMPORTS
# ============================================================
import operator                                      # operator.add is the reducer for nlist
from typing import Annotated, List, Literal, TypedDict  # Literal is used for the Command type hint
from langgraph.graph import END, START, StateGraph   # Entry/exit points and the graph builder
from langgraph.types import Command, interrupt       # Command routes and resumes; interrupt pauses
from langgraph.checkpoint.memory import InMemorySaver  # The checkpointer: required for pausing

# ============================================================
# 2. DEFINE THE STATE AND NODES
# ============================================================
class State(TypedDict):                              # The shared whiteboard
    nlist: Annotated[List[str], operator.add]        # List with a reducer: updates are ADDED

def node_a(state: State) -> Command[Literal["b", "c", "__end__"]]:  # Decision node
    print("  [node a starts]")                       # Marker line: shows every time node a starts
    select = state["nlist"][-1]                      # Take the LAST item of nlist
    if select == "b":                                # If it is "b"...
        next_node = "b"                              # ...go to "b"
    elif select == "c":                              # If it is "c"...
        next_node = "c"                              # ...go to "c"
    elif select == "q":                              # If it is "q"...
        next_node = END                              # ...stop
    else:                                            # Anything else: ask a human
        admin = interrupt(f"Unexpected input '{select}'")  # PAUSE here; after resume this returns the answer
        print(f"  [node a got the answer: {admin}]") # Marker line: shows the answer arrived
        if admin == "continue":                      # If the human said "continue"...
            next_node = "b"                          # ...go to "b"
        else:                                        # Otherwise...
            next_node = END                          # ...stop
            select = "q"                             # ...and record "q"
    return Command(update=State(nlist=[select]), goto=next_node)  # Update the State and choose the next node

def node_b(state: State) -> State:                   # Road 1
    return State(nlist=["B"])                        # Add "B"

def node_c(state: State) -> State:                   # Road 2
    return State(nlist=["C"])                        # Add "C"

# ============================================================
# 3. BUILD THE GRAPH WITH MEMORY
# ============================================================
builder = StateGraph(State)                          # Create the builder
builder.add_node("a", node_a)                        # Register node "a"
builder.add_node("b", node_b)                        # Register node "b"
builder.add_node("c", node_c)                        # Register node "c"
builder.add_edge(START, "a")                         # Begin at "a"
builder.add_edge("b", END)                           # After "b", finish
builder.add_edge("c", END)                           # After "c", finish
graph = builder.compile(checkpointer=InMemorySaver())  # Compile WITH a checkpointer

# ============================================================
# 4. SCRIPTED EXPERIMENTS
# ============================================================
print("--- 1. Normal input (no pause) ---")          # Section label
t1 = {"configurable": {"thread_id": "1"}}            # Thread 1
print(graph.invoke(State(nlist=["b"]), t1))          # "b" is expected, so the graph never pauses

print("--- 2. Unexpected input: the graph pauses ---")  # Section label
t2 = {"configurable": {"thread_id": "2"}}            # Thread 2
paused = graph.invoke(State(nlist=["p"]), t2)        # "p" is unexpected, so node a calls interrupt(...)
print(paused)                                        # Show the whole result, including '__interrupt__'
print("has interrupt:", "__interrupt__" in paused)   # True means "the graph is paused"
print("question:", paused["__interrupt__"][-1].value)  # The question passed to interrupt(...)

print("--- 3. Look at the paused graph ---")         # Section label
snap = graph.get_state(t2)                           # Read the saved snapshot of thread 2 (Lesson 4 tool)
print("saved state:", snap.values)                   # The State at the moment of the pause
print("waiting at:", snap.next)                      # The node that is waiting: ('a',)

print("--- 4. Resume with 'continue' ---")           # Section label
print(graph.invoke(Command(resume="continue"), t2))  # RESUME thread 2: node a starts AGAIN, interrupt returns "continue"
print("waiting at:", graph.get_state(t2).next)       # () means nothing is waiting any more

print("--- 5. Another thread: resume with 'stop' ---")  # Section label
t3 = {"configurable": {"thread_id": "3"}}            # Thread 3
graph.invoke(State(nlist=["p"]), t3)                 # Pause thread 3 (the first "[node a starts]" line)
print(graph.invoke(Command(resume="stop"), t3))      # Resume with "stop" (the second "[node a starts]" line)

print("--- 6. No checkpointer: it cannot resume ---")  # Section label
graph_no_memory = builder.compile()                  # Compile WITHOUT a checkpointer
first = graph_no_memory.invoke(State(nlist=["p"]))   # It looks like it pauses...
print("paused:", "__interrupt__" in first)           # ...True, but nothing was saved
try:                                                 # Try to resume
    graph_no_memory.invoke(Command(resume="continue"))  # There is nothing to resume from
except Exception as e:                               # Catch the error LangGraph raises
    print(type(e).__name__)                          # Print the error's name

# ============================================================
# 5. OUTPUT (checked by running it)
# ============================================================
# --- 1. Normal input (no pause) ---
#   [node a starts]
# {'nlist': ['b', 'b', 'B']}
# --- 2. Unexpected input: the graph pauses ---
#   [node a starts]
# {'nlist': ['p'], '__interrupt__': [Interrupt(value="Unexpected input 'p'", id='...', response_schema=None)]}
# has interrupt: True
# question: Unexpected input 'p'
# --- 3. Look at the paused graph ---
# saved state: {'nlist': ['p']}
# waiting at: ('a',)
# --- 4. Resume with 'continue' ---
#   [node a starts]                                  <- node a began AGAIN
#   [node a got the answer: continue]
# {'nlist': ['p', 'p', 'B']}
# waiting at: ()
# --- 5. Another thread: resume with 'stop' ---
#   [node a starts]                                  <- first run (pause)
#   [node a starts]                                  <- second run (after resume)
#   [node a got the answer: stop]
# {'nlist': ['p', 'q']}
# --- 6. No checkpointer: it cannot resume ---
#   [node a starts]
# paused: True
# RuntimeError
