# ============================================================
# 1. IMPORTS
# ============================================================
from IPython.display import Image, display           # Notebook-only picture tools; NOT used in this .py file
import operator                                      # operator.add is the reducer for nlist
from typing import Annotated, List, Literal, TypedDict  # Literal is used for the Command type hint
from langgraph.graph import END, START, StateGraph   # Entry/exit points and the graph builder
from langgraph.types import Command, interrupt       # Command is used for routing AND resuming; interrupt pauses the graph (NEW use)
from langgraph.checkpoint.memory import InMemorySaver  # The checkpointer: REQUIRED for pausing and resuming

# ============================================================
# 2. DEFINE THE STATE
# ============================================================
class State(TypedDict):                              # The shared whiteboard
    nlist: Annotated[List[str], operator.add]        # List with a reducer: updates are ADDED

# ============================================================
# 3. DEFINE THE NODES
# ============================================================
def node_a(state: State) -> Command[Literal["b", "c", "__end__"]]:  # Decision node; the hint lists where it may jump
    print("Entered 'a' node")                        # Shows how many times this node starts (you will see it run TWICE after a pause)
    select = state["nlist"][-1]                      # Take the LAST item of nlist (the newest message)
    if select == "b":                                # If it is "b"...
        next_node = "b"                              # ...go to node "b"
    elif select == "c":                              # If it is "c"...
        next_node = "c"                              # ...go to node "c"
    elif select == "q":                              # If it is "q"...
        next_node = END                              # ...stop the graph
    else:                                            # For anything else, ask a human
        admin = interrupt(f"Unexpected input '{select}'")  # PAUSE here; after resume this line returns the human's answer
        print(admin)                                 # Show the answer the human gave
        if admin == "continue":                      # If the human said "continue"...
            next_node = "b"                          # ...treat it like "b"
        else:                                        # For any other answer...
            next_node = END                          # ...stop the graph
            select = "q"                             # ...and record "q" so the loop knows to quit
    return Command(                                  # Return a State update AND the next node together
        update=State(nlist=[select]),                # Add the message to nlist
        goto=next_node                               # Which node runs next
    )                                                # End of the Command

def node_b(state: State) -> State:                   # Road 1
    return State(nlist=["B"])                        # Add "B"

def node_c(state: State) -> State:                   # Road 2
    return State(nlist=["C"])                        # Add "C"

# ============================================================
# 4. BUILD THE GRAPH WITH MEMORY
# ============================================================
builder = StateGraph(State)                          # Create the builder
builder.add_node("a", node_a)                        # Register node "a"
builder.add_node("b", node_b)                        # Register node "b"
builder.add_node("c", node_c)                        # Register node "c"
builder.add_edge(START, "a")                         # FIXED edge: begin at "a"
builder.add_edge("b", END)                           # FIXED edge: after "b", finish
builder.add_edge("c", END)                           # FIXED edge: after "c", finish

memory = InMemorySaver()                             # The checkpointer (saves the State when the graph pauses)
config = {"configurable": {"thread_id": "1"}}        # Same thread for every call, so the paused graph can be found again
graph = builder.compile(checkpointer=memory)         # Compile WITH the checkpointer

# ============================================================
# 5. RUN THE LOOP (handles the pause)
# ============================================================
while True:                                          # Repeat until we break out
    user = input("b, c, or q to quit: ")             # Ask you to type b, c, or q (or anything else to trigger the pause)
    input_state = State(nlist=[user])                # Wrap what you typed in a State
    result = graph.invoke(input_state, config)       # Run the graph; it may PAUSE inside node a

    if "__interrupt__" in result:                    # Did the graph pause?
        print(f"Interrupt:{result}")                 # Show the whole result so you can see the __interrupt__ part
        msg = result["__interrupt__"][-1].value      # Get the question that was passed to interrupt(...)
        print(msg)                                   # Print the question
        human = input(f"\n{msg}: ")                  # Ask the human for an answer (type "continue" to carry on)

        human_response = Command(                    # Build the "resume" instruction
            resume=human                             # The answer that interrupt(...) will return inside node a
        )                                            # End of the Command
        result = graph.invoke(human_response, config)  # RESUME: same config (same thread) continues the paused graph

    print(result)                                    # Print the final State of this round
    if result["nlist"][-1] == "q":                   # If the last item is "q"...
        print("quit")                                # ...say we are quitting
        break                                        # ...and leave the loop

# ============================================================
# 6. OUTPUT (checked by running it; type  b, p, continue, p, stop  in that order)
# ============================================================
# Entered 'a' node
# {'nlist': ['b', 'b', 'B']}
# Entered 'a' node                                   <- you typed p
# Interrupt:{'nlist': ['b', 'b', 'B', 'p'], '__interrupt__': [Interrupt(value="Unexpected input 'p'", ...)]}
# Unexpected input 'p'                               <- the question
# (you type: continue)
# Entered 'a' node                                   <- node a started AGAIN after the resume
# continue                                           <- interrupt(...) returned the answer
# {'nlist': ['b', 'b', 'B', 'p', 'p', 'B']}
# Entered 'a' node                                   <- you typed p again
# Interrupt:{...}
# Unexpected input 'p'
# (you type: stop)
# Entered 'a' node
# stop
# {'nlist': ['b', 'b', 'B', 'p', 'p', 'B', 'p', 'q']}
# quit