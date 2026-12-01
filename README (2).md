# LangGraph

Main notes file for the **LangGraph Essentials (Python)** course.
New lessons are added to this file one by one, after I practice them.

## Contents

- [Part 1: LangGraph Notes](#part-1-langgraph-notes)
- [Part 2: Course Setup](#part-2-course-setup)
- [Part 3: Course Plan and Progress](#part-3-course-plan-and-progress)
- [Part 4: Lessons](#part-4-lessons)

---

# Part 1: LangGraph Notes

## 1.1 What is LangGraph?

LangGraph is a library for building AI applications as a **graph**: a set of steps (**nodes**) connected by paths (**edges**), with a shared memory (**state**) that every step can read and update.

It is made by the same team as LangChain and is designed for **agents and complex, stateful workflows**.

## 1.2 Why did it come?

- Early LangChain apps were **chains**: a fixed, straight line.

  ```
  Prompt -> LLM -> Output Parser -> Done
  ```

- People wanted **agents**: think, use a tool, look at the result, think again, repeat.
- LangChain's `AgentExecutor` did this with a hidden while-loop, which was hard to see inside, control, or change.
- LangGraph gives developers **full control over agent logic**.

## 1.3 Why do we need it?

| Need | Meaning |
|---|---|
| Loops | "Try again until the answer is good" |
| Branching | "If billing question, go to node A, else node B" |
| Memory | Remember the conversation and task progress |
| Pause and resume | Wait for human approval, then continue |
| Multiple agents | Several agents working together |
| Reliability | Resume from the last step after a crash |

## 1.4 Core concepts

| Concept | Meaning |
|---|---|
| **State** | Shared data object (usually a `TypedDict`) that travels through the whole graph |
| **Node** | A Python function: reads the state, does work, returns the keys it wants to update |
| **Edge** | A connection that decides which node runs next |
| **Normal edge** | Always go from A to B |
| **Conditional edge** | A router function reads the state and returns the next node's name (this makes loops and branches) |
| **Reducer** | Rule for how updates merge into the state (for example, append to a list instead of replacing it) |
| **Checkpointer** | Saves the state after every step; gives memory (`thread_id`), pause/resume and crash recovery |

## 1.5 Typical agent loop

```
START -> LLM node -> (needs a tool?) -yes-> Tool node --+
                           |                            |
                           no                           |
                           v                            |
                          END        <------------------+ (back to LLM)
```

## 1.6 LangChain vs LangGraph

| Problem | LangChain (chains) | LangGraph |
|---|---|---|
| Loops and retries | Hard, hidden in AgentExecutor | Natural, you draw the loop |
| Complex branching | Limited | Conditional edges |
| Persistent memory | Manual work | Built-in checkpointers |
| Human-in-the-loop | Very hard | Built-in `interrupt` |
| Multi-agent systems | Awkward | Designed for it |
| Debugging | Black box | Every step visible and replayable |
| Resume after failure | Not supported | Resume from last checkpoint |
| Fine-grained control | Low | High |

**LangGraph does not replace LangChain. They work together:**

- **LangChain** = the ingredients (models, prompts, tools, retrievers, parsers)
- **LangGraph** = the recipe with decisions and repeats (orchestration)

**Analogy:** a chain is a one-way road; a graph is a city map with intersections, roundabouts and traffic signals.

## 1.7 Features to master

- [ ] State, nodes and edges
- [ ] Conditional edges
- [ ] Checkpointers and memory (`MemorySaver`, `thread_id`)
- [ ] Human-in-the-loop (`interrupt`, resume)
- [ ] `ToolNode` and `create_react_agent`
- [ ] Streaming
- [ ] Subgraphs
- [ ] Multi-agent patterns (supervisor, router, hierarchical)

## 1.8 Practice project ideas

1. Simple chatbot with memory
2. Tool-using agent (search + calculator)
3. RAG agent that decides when to retrieve and grades its own answers
4. Multi-agent system (researcher + writer + reviewer)
5. Workflow with human approval before a risky action

## 1.9 Resources

- Official docs: https://langchain-ai.github.io/langgraph
- LangChain Academy: free "Introduction to LangGraph" course
- LangGraph examples on GitHub

> APIs change quickly. Always check the current docs for exact imports and recommended patterns.

---

# Part 2: Course Setup

## 2.1 Folder structure

```
LangGraph-/
├── README.md              <- this file (main notes)
├── requirements.txt       <- list of installed packages
├── .gitignore             <- files git should ignore
├── .env                   <- real API keys (never upload this)
├── .env.example           <- template showing which keys are needed
├── .venv/                 <- virtual environment (never upload this)
├── notes/                 <- extra notes
├── lesson1_nodes/         <- course notebook and my practice code
├── lesson2_edges/
├── lesson3_conditional_edges/
├── lesson4_memory/
├── lesson5_interrupt/
└── lesson6_application/
```

## 2.2 Create the folders (PowerShell)

Run these in the project folder (`D:\Course2\LangGraph-`):

```powershell
mkdir notes                            # folder for extra notes
mkdir lesson1_nodes                    # one folder per lesson
mkdir lesson2_edges
mkdir lesson3_conditional_edges
mkdir lesson4_memory
mkdir lesson5_interrupt
mkdir lesson6_application
New-Item .gitignore -ItemType File     # empty git ignore file
```

## 2.3 Create and activate the virtual environment

A virtual environment keeps this course's packages separate from the rest of the computer.

```powershell
python -m venv .venv                   # create the environment in a folder named .venv
.\.venv\Scripts\Activate.ps1           # turn it on; the prompt will start with (.venv)
```

If PowerShell says "running scripts is disabled", run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

## 2.4 `requirements.txt`

```
langgraph
langchain
langchain-google-genai
ipykernel
python-dotenv
```

| Package | Why it is needed |
|---|---|
| `langgraph` | Build the graphs |
| `langchain` | Models, tools and prompts |
| `ipykernel` | Lets VS Code run Jupyter notebooks |
| `langchain-google-genai` | Lets LangChain and LangGraph call Gemini models |
| `python-dotenv` | Loads API keys from the `.env` file |

Install everything:

```powershell
python -m pip install --upgrade pip    # update pip itself
pip install -r requirements.txt        # install all packages in the list
```

Later lessons may need a model provider package, such as `langchain-openai` or `langchain-anthropic`. After installing, `pip freeze > requirements.txt` saves the exact versions that work.

## 2.5 `.gitignore`

```
.venv/
.env
__pycache__/
.ipynb_checkpoints/
```

This keeps the environment, API keys and temporary files out of git.

## 2.6 `.env.example` and `.env`

`.env.example` is a template that is safe to upload. `.env` holds the real keys and is never uploaded.

```
# Google Gemini (free key from Google AI Studio)
GOOGLE_API_KEY=your-google-key-here

# LangSmith (optional: tracing and debugging); keep false until you have a real key
LANGSMITH_TRACING=false
```

Create the real `.env` from the template, then replace the placeholders:

```powershell
Copy-Item .env.example .env            # copy the template to a real .env file
```

Load the keys in code:

```python
from dotenv import load_dotenv         # load_dotenv reads the .env file
load_dotenv()                          # makes the keys available to the program
```

Lessons 1 to 3 do not call a model, so no keys are needed for them.

## 2.7 Connect VS Code

1. Install the **Python** and **Jupyter** extensions.
2. Press `Ctrl+Shift+P`, choose **Python: Select Interpreter**, and pick the one inside `.venv`.
3. Open a notebook, click **Select Kernel** (top right), and choose the same `.venv`.

## 2.8 Test the setup

Create `lesson1_nodes/test.py`:

```python
from langgraph.graph import StateGraph    # if this import works, langgraph is installed correctly
print("LangGraph is ready")               # confirmation message
```

Run it:

```powershell
python lesson1_nodes\test.py
```

If it prints `LangGraph is ready`, the setup is done.

## 2.9 Save work with git

```powershell
git add .                              # stage all files (ignored files are skipped)
git commit -m "Finish lesson 1"        # save a snapshot; change the message for each lesson
```

## 2.10 Every time I come back

```powershell
cd D:\Course2\LangGraph-
.\.venv\Scripts\Activate.ps1
```

## 2.11 Gemini API key (free)

1. Create a free key in **Google AI Studio** (aistudio.google.com).
2. Open the real `.env` file in the project root (`D:\Course2\LangGraph-\.env`). Do **not** put the key in `.env.example`, because that file is uploaded to GitHub.
3. Add this line, using your real key:

```
GOOGLE_API_KEY=paste-your-real-key-here
```

Rules for the line:
- Use the name `GOOGLE_API_KEY`. The Gemini integration looks for `GOOGLE_API_KEY` first, then `GEMINI_API_KEY` as a fallback.
- No spaces around `=` and no quotes.
- A minimal `.env` looks like this:

```
GOOGLE_API_KEY=your-real-key
LANGSMITH_TRACING=false
```

4. Install the Gemini package (it is already in `requirements.txt`):

```powershell
pip install langchain-google-genai
```

Never share the key in chat, screenshots or GitHub. If it leaks, delete it in AI Studio and create a new one.

## 2.12 Test the Gemini key

Create `test_gemini.py` in the project root:

```python
from dotenv import load_dotenv                             # load_dotenv reads the .env file
from langchain_google_genai import ChatGoogleGenerativeAI  # LangChain's wrapper for Gemini models

load_dotenv()                                              # puts GOOGLE_API_KEY into environment variables

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")     # create the model; the key is found automatically
reply = llm.invoke("Say hello in one short sentence.")     # send one question to Gemini
print(reply.content)                                       # print the answer text
```

Run it:

```powershell
python test_gemini.py
```

If it prints a short greeting, the key works.

Notes:
- **Model names change.** Free-tier access differs by model and changes over time. If you get a "model not found" or quota error, open AI Studio and use a model name it lists for your key.
- **Lessons 1 to 3 do not need the key.** It is first needed when a lesson calls a model, probably Lesson 6.

## 2.13 Why there is no `config.py`

Reading `.env` takes two lines, so a separate config file is not needed:

```python
from dotenv import load_dotenv   # load_dotenv reads the .env file
load_dotenv()                    # puts the keys into environment variables
```

After that, the Gemini package finds `GOOGLE_API_KEY` by itself. A `config.py` only becomes useful in a bigger project where many files share the same settings.

---

# Part 3: Course Plan and Progress

Course: **LangGraph Essentials (Python)**, 6 video lessons (about 55 minutes in total) plus a feedback survey.

| # | Lesson | Video | Main idea | Status |
|---|---|---|---|---|
| 1 | Nodes | 8 min | State and nodes | [x] |
| 2 | Edges | 8 min | Connecting nodes | [x] |
| 3 | Conditional Edges | 8 min | Routing, branching, loops | [x] |
| 4 | Memory | 4 min | Remembering across runs | [x] |
| 5 | Interrupt, Human in the Loop | 8 min | Pause and resume | [x] |
| 6 | Application | 19 min | Everything combined | [ ] |
| - | Module 1 Feedback | survey | 2 questions | [ ] |

## Suggested schedule

| Day | Work | Output |
|---|---|---|
| 1 | Lessons 1 and 2, code along | Notes with commented code |
| 2 | Lesson 3 | A looping graph |
| 3 | Lessons 4 and 5 | Memory plus an approval step |
| 4 | Lesson 6, part 1 | Watch and code along |
| 5 | Lesson 6, part 2, and the survey | My own mini app |

---

# Part 4: Lessons

Each lesson is added here after I understand it and practice it. Pattern for every lesson:

1. What is it?
2. How does it work?
3. How to create it
4. Practice code (a side comment on every line)
5. Quick recap and exercises

## Lesson 1: Nodes (State and Nodes)

### 1. The big picture: why a "graph"?

Imagine a small office with three workers: A checks the order, B packs it, C ships it. There is a **folder** on the desk. Each worker picks it up, reads it, writes something new on it, and passes it on.

| Office | LangGraph |
|---|---|
| The folder with information | **State** |
| Each worker | **Node** |
| "After A, go to B" | **Edge** |
| The whole office process | **Graph** |

Lesson 1 covers the **folder (State)** and the **workers (Nodes)**. Edges are the topic of Lesson 2, but a few edges are needed just to run the examples.

### 2. What is State?

**State is the shared data of the program while the graph is running.** Think of a whiteboard in the middle of the room: every node can read it and write on it. It is the only way nodes share information.

Before the graph runs, LangGraph needs to know what is on the whiteboard: which names (keys) exist and what type each one holds. We describe that with a `TypedDict`:

```python
class State(TypedDict):
    nlist: List[str]
```

In plain English: *"The whiteboard has one section called `nlist`, and it holds a list of text strings."*

- A `TypedDict` is a normal Python dictionary with a label saying which keys are allowed and what type each value is. It does not change how the dictionary works at runtime.
- A State can have many keys, and each key is its own section on the whiteboard.

```python
class State(TypedDict):
    nlist: List[str]    # a list of messages
    count: int          # a number
```

### 3. What is a Node?

**A node is a normal Python function that does one job.** Every node follows the same pattern:

```
State comes IN  -->  [ your code runs ]  -->  an UPDATE goes OUT
```

1. It **receives the current State** as input.
2. It **does something** (print, calculate, call an AI model, search a database).
3. It **returns an update** saying what to change.

Two rules:
- **Rule 1:** a node receives the **whole** State. It can read every key.
- **Rule 2:** a node returns **only what it wants to change**. The other keys stay untouched.

> A node does not edit the State directly. It **returns an update**, and LangGraph applies it.

### 4. What happens when an update comes back? (the most important idea)

LangGraph has to decide how to combine the update with what is already in the State. There are two ways.

**Way 1: Replace (the default).** The new value replaces the old value.

```
Before:        nlist = ["Hello Node a, how are you?"]
Node returns:  nlist = ["Hello World from Node a"]
After:         nlist = ["Hello World from Node a"]      <- old message is gone
```

**Way 2: Add to it (using a reducer).** A reducer is a rule for combining old and new. A chat history is the classic example: you never want to throw away old messages.

```python
nlist: Annotated[List[str], operator.add]
```

Read it as: *"`nlist` is a list of strings, and when an update comes in, combine it with the old list using `+`."*

```
Before:        nlist = ["Start"]
Node returns:  nlist = ["Hello from step_a"]
After:         nlist = ["Start", "Hello from step_a"]    <- old kept, new added
```

| | No reducer | With reducer |
|---|---|---|
| Behavior | Replace | Add to |
| Old data | Lost | Kept |
| Good for | Counters, flags, "latest answer" | Message history, logs, collected results |
| Code | `nlist: List[str]` | `nlist: Annotated[List[str], operator.add]` |

You can mix both in one State. Each key has its own rule.

### 5. How a graph is built (four steps)

```python
builder = StateGraph(State)            # Step 1: create the builder ("my whiteboard looks like State")
builder.add_node("a", node_a)          # Step 2: add a worker (name tag "a", job = node_a)
builder.add_edge(START, "a")           # Step 3: connect: work begins at "a"
builder.add_edge("a", END)             #         and finishes after "a"
graph = builder.compile()              # Step 4: check the design and make it runnable
```

- The node name (`"a"`) is just a label you choose; edges refer to it.
- `START` and `END` are special markers for the entrance and the exit. They do no work.
- Until you `compile()`, the builder is only a blueprint.

### 6. Running the graph

`graph.invoke(initial_state)` means *"start the graph with this starting State."* Inside, in order:

1. LangGraph puts `initial_state` on the whiteboard.
2. It follows the edge from `START` to node `a`.
3. It calls `node_a` with the current State.
4. `node_a` returns an update.
5. LangGraph applies the update (replace or add, depending on the key's rule).
6. It follows the edge from `a` to `END` and stops.
7. `invoke` returns the **final State**.

### 7. Reading the diagram

```
__start__  -->  a  -->  __end__
```

`__start__` and `__end__` are the entrance and exit, `a` is the node, and the arrows are edges. Drawing the graph is a handy way to check that what you built is what you meant to build.

### 8. Common beginner mistakes

| Mistake | What happens | Fix |
|---|---|---|
| Forgetting `compile()` | The builder has no `invoke` | Use `graph = builder.compile()`, then `graph.invoke` |
| Expecting old data to stay without a reducer | Old data is replaced | Add a reducer such as `operator.add` |
| Returning something that is not a dict | Error | A node must return a dict (or a `State`) |
| Using a key not defined in the State | Error or ignored | Add the key to the `TypedDict` first |
| Paths that do not reach `END` | Invalid or never finishes | Every path must end at `END` |

### 9. Files for this lesson

```
LangGraph-/
└── lesson1_nodes/
    ├── a_basic_graph.py       <- the course code (one node)
    └── b_reducer_graph.py     <- the extras (two nodes and a reducer)
```

Both files are plain Python scripts, so Jupyter is not needed. The notebook picture (`display(Image(...))`) is replaced by a text diagram, because pictures only show inside notebooks. All imports from the course are kept; the comments say which ones are used now and which are for later lessons.

### 10. File 1: `lesson1_nodes/a_basic_graph.py`

**What it does:** builds the smallest graph (`START -> a -> END`), prints its diagram, and runs it. It shows that a node's update **replaces** the old value.

```python
# ============================================================
# 1. IMPORTS
# ============================================================
from IPython.display import Image, display           # Show pictures inside a Jupyter notebook; NOT used in this .py file (a script cannot show the picture)
import operator                                      # Python's operator module; operator.add is a reducer, used in b_reducer_graph.py (not used here)
from typing import Annotated, List, Literal, TypedDict  # List and TypedDict are used here; Annotated is used in file b; Literal is for later lessons (conditional edges)
from langgraph.graph import END, START, StateGraph   # END and START = exit and entry points, StateGraph = the graph builder (all three are used here)
from langgraph.types import Command, interrupt       # Command and interrupt are for later lessons (routing and human-in-the-loop); not used yet

# ============================================================
# 2. DEFINE THE STATE
# ============================================================
class State(TypedDict):                              # Create the State class; TypedDict makes it behave like a dictionary with fixed keys
    nlist: List[str]                                 # One key called "nlist" that must hold a list of strings

# ============================================================
# 3. DEFINE THE NODE
# ============================================================
def node_a(state: State) -> State:                   # A node is a function; it receives the current State and returns an update
    print(f"node a is receiving {state['nlist']}")   # Print what the node received, so we can watch the data flowing in
    note = "Hello World from Node a"                 # Create the text this node wants to add
    return State(nlist=[note])                       # Return a State with nlist = [note]; this REPLACES the old nlist (no reducer yet)

# ============================================================
# 4. BUILD THE GRAPH
# ============================================================
builder = StateGraph(State)                          # Create the builder and tell it what our State looks like
builder.add_node("a", node_a)                        # Register the node: the name is "a", the function is node_a
builder.add_edge(START, "a")                         # Edge: the graph begins at node "a"
builder.add_edge("a", END)                           # Edge: after node "a" the graph finishes
graph = builder.compile()                            # Check the graph is valid and turn it into a runnable object

# ============================================================
# 5. DRAW THE GRAPH
# ============================================================
print(graph.get_graph().draw_mermaid())              # Print the graph diagram as text (works in a script, no internet needed)
# display(Image(graph.get_graph().draw_mermaid_png())) # Notebook only: draw the graph as a picture (needs internet); keep it commented in a .py file

# ============================================================
# 6. RUN THE GRAPH
# ============================================================
initial_state = State(                               # Create the starting State
    nlist=["Hello Node a, how are you?"]             # Put one message in the list as the starting data
)                                                    # End of the starting State
result = graph.invoke(initial_state)                 # Run the graph from START to END and keep the final State
print(result)                                        # Print the final State

# ============================================================
# 7. OUTPUT (what you should see after the diagram text)
# ============================================================
# node a is receiving ['Hello Node a, how are you?']   <- printed by node_a while the graph runs
# {'nlist': ['Hello World from Node a']}               <- the final State
#
# Notice: the starting message is gone. The node's update REPLACED the list.
```

**How to run** (from the project root, with `.venv` activated):

```powershell
python lesson1_nodes\a_basic_graph.py
```

### 11. File 2: `lesson1_nodes/b_reducer_graph.py`

**What it does:** builds a two-node graph (`START -> a -> b -> END`). It shows a **reducer** that appends to a list, a key without a reducer that gets replaced, and nodes returning plain dicts.

```python
# ============================================================
# 1. IMPORTS
# ============================================================
from IPython.display import Image, display           # Show pictures inside a Jupyter notebook; NOT used in this .py file
import operator                                      # operator.add joins two lists together; used here as the reducer
from typing import Annotated, List, Literal, TypedDict  # Annotated, List and TypedDict are used here; Literal is for later lessons
from langgraph.graph import END, START, StateGraph   # END and START = exit and entry points, StateGraph = the graph builder
from langgraph.types import Command, interrupt       # For later lessons (routing and human-in-the-loop); not used yet

# ============================================================
# 2. DEFINE THE STATE
# ============================================================
class State2(TypedDict):                             # A State with two keys
    nlist: Annotated[List[str], operator.add]        # Annotated attaches a reducer: new lists are ADDED to the old list instead of replacing it
    count: int                                       # No reducer here, so each update to "count" REPLACES the old value

# ============================================================
# 3. DEFINE THE NODES
# ============================================================
def step_a(state: State2):                           # First node; it receives the current State
    print(f"step_a receives {state['nlist']}")       # Show what this node sees when it starts
    return {                                         # Return a plain dict; only the keys we want to update are needed
        "nlist": ["Hello from step_a"],              # The reducer adds this list to the end of the existing nlist
        "count": state["count"] + 1,                 # Read the old count, add 1, and replace the old count with it
    }                                                # End of the update

def step_b(state: State2):                           # Second node; it also receives the current State
    print(f"step_b receives {state['nlist']}")       # Show what this node sees (it should include step_a's message)
    return {                                         # Return only the keys to update
        "nlist": ["Hello from step_b"],              # The reducer appends this message after the others
        "count": state["count"] + 1,                 # Add 1 to count again (replace with the new value)
    }                                                # End of the update

# ============================================================
# 4. BUILD THE GRAPH
# ============================================================
builder2 = StateGraph(State2)                        # Create a builder using this State
builder2.add_node("a", step_a)                       # Register the first node with the name "a"
builder2.add_node("b", step_b)                       # Register the second node with the name "b"
builder2.add_edge(START, "a")                        # Start the graph at node "a"
builder2.add_edge("a", "b")                          # After "a", always go to "b"
builder2.add_edge("b", END)                          # After "b", finish the graph
graph2 = builder2.compile()                          # Compile the graph so it can run

# ============================================================
# 5. DRAW THE GRAPH
# ============================================================
print(graph2.get_graph().draw_mermaid())             # Print the graph diagram as text (works in a script, no internet needed)
# display(Image(graph2.get_graph().draw_mermaid_png())) # Notebook only: draw the graph as a picture (needs internet); keep it commented in a .py file

# ============================================================
# 6. RUN THE GRAPH
# ============================================================
result = graph2.invoke({"nlist": ["Start"], "count": 0})  # Run with a starting State; a plain dict works as input
print(result)                                        # Print the final State

# ============================================================
# 7. OUTPUT (what you should see after the diagram text; check that yours matches)
# ============================================================
# step_a receives ['Start']
# step_b receives ['Start', 'Hello from step_a']
# {'nlist': ['Start', 'Hello from step_a', 'Hello from step_b'], 'count': 2}
#
# Notice: nlist GREW (reducer), count was REPLACED (0, then 1, then 2).
```

**How to run:**

```powershell
python lesson1_nodes\b_reducer_graph.py
```

### 12. Which import is used where

| Import | `a_basic_graph.py` | `b_reducer_graph.py` | Later lessons |
|---|---|---|---|
| `Image`, `display` | no (notebook only) | no (notebook only) | notebooks |
| `operator` | no | yes (reducer) | memory and messages |
| `TypedDict`, `List` | yes | yes | yes |
| `Annotated` | no | yes | yes |
| `Literal` | no | no | Lesson 3 (conditional edges) |
| `END`, `START`, `StateGraph` | yes | yes | yes |
| `Command` | no | no | Lesson 3 (routing) |
| `interrupt` | no | no | Lesson 5 (human in the loop) |

Unused imports do not cause errors; the editor only shows a grey "unused" hint. If `from IPython.display import ...` fails, run `pip install ipython`.

### 13. Why Lesson 1 needs no API key and no `config.py`

**No API key.** Lesson 1 only builds a graph out of plain Python functions. No node calls a language model, so there is nothing to authenticate. The same is true of Lessons 2 and 3. The only network use is `draw_mermaid_png()`, which needs internet to draw a picture but no key. The first lesson likely to need the Gemini key is Lesson 6 (Application).

**No `config.py`.** A separate config file is not needed for this course. Reading `.env` takes two lines at the top of a script or notebook:

```python
from dotenv import load_dotenv   # load_dotenv reads the .env file
load_dotenv()                    # puts the keys into environment variables
```

After that, the Gemini package finds the key automatically from the environment variable `GOOGLE_API_KEY`, so there is no need to pass it by hand. A `config.py` only becomes useful in a bigger project where many files share the same settings.

**Watch out:** if `.env` still holds placeholder text and has `LANGSMITH_TRACING=true`, LangGraph may try to send traces with a fake key and print warnings. Keep it `false` until you have a real key.

### 14. Quick recap

| Concept | One-line meaning |
|---|---|
| State | Shared data that flows through the graph |
| `TypedDict` | Way to describe the State's keys and types |
| Node | A function: takes State in, returns an update |
| Nodes return only what changed | Other keys stay untouched |
| Default behavior | New value **replaces** old value |
| Reducer (`Annotated[..., operator.add]`) | New value is **added** to old value |
| `StateGraph(State)` | Builder for the graph |
| `add_node(name, fn)` | Register a node |
| `add_edge(a, b)` | Run `b` after `a` |
| `compile()` | Make the graph runnable |
| `invoke(state)` | Run the graph and get the final State |

### 15. Exercises

1. In `a_basic_graph.py`, change the starting message and run it again. What does the final State contain?
2. Add a second key `count: int` to `a_basic_graph.py` and increase it inside `node_a`.
3. In `b_reducer_graph.py`, remove `Annotated[..., operator.add]` from `nlist` and run it again. What changes, and why?
4. Add a third node `step_c` between `b` and `END` that adds `"Hello from step_c"`.
5. Check that the printed diagram of `graph2` shows `__start__ -> a -> b -> __end__`.

### 16. Check yourself

1. If a State has keys `nlist` and `count`, and a node only returns `{"count": 5}`, what happens to `nlist`?
2. Why did the starting message disappear in `a_basic_graph.py`?
3. What single change would keep the starting message?
4. Why can you not run `builder.invoke(...)` directly?

Answers: (1) `nlist` stays unchanged. (2) The default is replace, so the node's new list replaced the old one. (3) Put a reducer on the key: `Annotated[List[str], operator.add]`. (4) The builder is only a blueprint; you must `compile()` it first.

## Lesson 2: Edges

### 1. What is an edge?

In Lesson 1, **nodes are the workers** and **State is the shared whiteboard**. An **edge** is the arrow that says **who works next**.

```
node a  ---edge--->  node b
```

An edge does no work and does not change the State. It only controls the **order** in which nodes run.

| Office | LangGraph |
|---|---|
| "After A finishes, B starts" | `add_edge("a", "b")` |
| "The day starts with A" | `add_edge(START, "a")` |
| "When D finishes, we close" | `add_edge("d", END)` |

### 2. Three shapes of edges

**Shape 1: Sequence (one after another).**

```python
builder.add_edge("b", "bb")
```

**Shape 2: Fan-out (one node starts many).** When one node has two or more edges leaving it, all the targets run **at the same time (in parallel)**.

```
        +--> b
a ------+
        +--> c
```

```python
builder.add_edge("a", "b")
builder.add_edge("a", "c")
```

**Shape 3: Fan-in (many nodes feed one).** When two or more edges point to one node, that node collects the results of the branches that lead into it.

```
bb --+
     +--> d
cc --+
```

```python
builder.add_edge("bb", "d")
builder.add_edge("cc", "d")
```

The whole course graph combines all three:

```
              +--> b --> bb --+
__start__ --> a               +--> d --> __end__
              +--> c --> cc --+
```

### 3. Parallel running: steps

LangGraph runs the graph in **steps**. In each step it runs **every node that is ready**, all together, then moves to the next step.

| Step | Nodes that run | Why |
|---|---|---|
| 1 | `a` | `START` points to it |
| 2 | `b` and `c` together | both are ready after `a` |
| 3 | `bb` and `cc` together | each is ready after its own parent |
| 4 | `d` | both its parents are done |

**Key idea:** nodes in the same step do not see each other's work. Both `b` and `c` see the State as it was after step 1, so `b` never prints `'C'`.

### 4. Why the reducer matters here

```python
nlist: Annotated[List[str], operator.add]
```

In step 2, `b` and `c` both write to `nlist` at the same moment. LangGraph must decide what to do with two updates to one key:

| Situation | Result |
|---|---|
| With a reducer (`operator.add`) | Both updates are combined: `["B"]` and `["C"]` are both added |
| Without a reducer | LangGraph cannot choose which value wins, so it raises an **error** |

> Rule: if two nodes can run in the same step and both write the same key, that key needs a reducer.

### 5. How to create it

| Step | What you write | Purpose |
|---|---|---|
| 1 | `class State(TypedDict)` with a reducer on `nlist` | Describe the State |
| 2 | One function per node | Each node adds its own letter |
| 3 | `builder = StateGraph(State)` | Create the builder |
| 4 | `builder.add_node(...)` for all 6 nodes | Register every node first |
| 5 | `builder.add_edge(...)` for every arrow | Draw the paths |
| 6 | `graph = builder.compile()` | Make it runnable |
| 7 | `graph.invoke({...})` | Run it |

Register nodes **before** adding edges that mention them. An edge to a name that is not registered gives an error.

### 6. Files for this lesson

```
LangGraph-/
└── lesson2_edges/
    ├── a_edges_graph.py          <- the course code (fan-out and fan-in)
    └── b_unequal_branches.py     <- the extra (branches of different length)
```

### 7. File 1: `lesson2_edges/a_edges_graph.py`

**What it does:** builds the course graph (`a` splits into `b` and `c`, each continues to `bb` and `cc`, then both meet at `d`). Every node adds its own letter to `nlist`, so the output shows the exact order things ran. The nodes `bb`, `cc` and `d` follow the same pattern as the visible nodes, because the course screenshot cuts them off.

```python
# ============================================================
# 1. IMPORTS
# ============================================================
from IPython.display import Image, display           # Show pictures inside a Jupyter notebook; NOT used in this .py file
import operator                                      # operator.add joins two lists; used as the reducer for nlist
from typing import Annotated, List, Literal, TypedDict  # Annotated, List, TypedDict are used here; Literal is for later lessons
from langgraph.graph import END, START, StateGraph   # END and START = exit and entry points, StateGraph = the graph builder
from langgraph.types import Command, interrupt       # For later lessons (routing and human-in-the-loop); not used yet

# ============================================================
# 2. DEFINE THE STATE
# ============================================================
class State(TypedDict):                              # The shared whiteboard
    nlist: Annotated[List[str], operator.add]        # A list with a reducer: every update is ADDED; needed because two nodes write at the same time

# ============================================================
# 3. DEFINE THE NODES
# ============================================================
def node_a(state: State) -> State:                   # First node
    print(f"Adding 'A' to {state['nlist']}")         # Show what the State looked like when this node started
    return State(nlist=["A"])                        # Add "A" (the reducer appends it to the old list)

def node_b(state: State) -> State:                   # Runs in parallel with node_c
    print(f"Adding 'B' to {state['nlist']}")         # Show what this node sees
    return State(nlist=["B"])                        # Add "B"

def node_c(state: State) -> State:                   # Runs in parallel with node_b
    print(f"Adding 'C' to {state['nlist']}")         # Show what this node sees (it does NOT see "B")
    return State(nlist=["C"])                        # Add "C"

def node_bb(state: State) -> State:                  # Follows node_b; runs in parallel with node_cc
    print(f"Adding 'BB' to {state['nlist']}")        # Show what this node sees
    return State(nlist=["BB"])                       # Add "BB"

def node_cc(state: State) -> State:                  # Follows node_c; runs in parallel with node_bb
    print(f"Adding 'CC' to {state['nlist']}")        # Show what this node sees
    return State(nlist=["CC"])                       # Add "CC"

def node_d(state: State) -> State:                   # The last node; it collects the work of both branches
    print(f"Adding 'D' to {state['nlist']}")         # Show what this node sees (everything so far)
    return State(nlist=["D"])                        # Add "D"

# ============================================================
# 4. BUILD THE GRAPH
# ============================================================
builder = StateGraph(State)                          # Create the builder and tell it what our State looks like

# Add nodes
builder.add_node("a", node_a)                        # Register node "a"
builder.add_node("b", node_b)                        # Register node "b"
builder.add_node("c", node_c)                        # Register node "c"
builder.add_node("bb", node_bb)                      # Register node "bb"
builder.add_node("cc", node_cc)                      # Register node "cc"
builder.add_node("d", node_d)                        # Register node "d"

# Add edges
builder.add_edge(START, "a")                         # The graph begins at "a"
builder.add_edge("a", "b")                           # FAN-OUT: after "a", go to "b"...
builder.add_edge("a", "c")                           # ...and ALSO to "c" (b and c run in the same step)
builder.add_edge("b", "bb")                          # SEQUENCE: after "b", go to "bb"
builder.add_edge("c", "cc")                          # SEQUENCE: after "c", go to "cc"
builder.add_edge("bb", "d")                          # FAN-IN: "bb" feeds "d"
builder.add_edge("cc", "d")                          # FAN-IN: "cc" also feeds "d"
builder.add_edge("d", END)                           # After "d", the graph finishes

# Compile
graph = builder.compile()                            # Check the graph is valid and make it runnable

# ============================================================
# 5. DRAW THE GRAPH
# ============================================================
print(graph.get_graph().draw_mermaid())              # Print the diagram as text (works in a script, no internet needed)
# display(Image(graph.get_graph().draw_mermaid_png())) # Notebook only: draw the graph as a picture (needs internet)

# ============================================================
# 6. RUN THE GRAPH
# ============================================================
initial_state = State(                               # Create the starting State
    nlist=["Initial String:"]                        # Start the list with one text item
)                                                    # End of the starting State
result = graph.invoke(initial_state)                 # Run the graph from START to END and keep the final State
print(result)                                        # Print the final State

# ============================================================
# 7. OUTPUT (checked by running it)
# ============================================================
# Adding 'A' to ['Initial String:']
# Adding 'B' to ['Initial String:', 'A']
# Adding 'C' to ['Initial String:', 'A']
# Adding 'BB' to ['Initial String:', 'A', 'B', 'C']
# Adding 'CC' to ['Initial String:', 'A', 'B', 'C']
# Adding 'D' to ['Initial String:', 'A', 'B', 'C', 'BB', 'CC']
# {'nlist': ['Initial String:', 'A', 'B', 'C', 'BB', 'CC', 'D']}
#
# Notice 1: B and C both saw only ['Initial String:', 'A'] (same step, they cannot see each other).
# Notice 2: BB and CC both saw 'B' and 'C' (they ran after step 2 finished).
# Notice 3: D saw everything, because it ran last.
# Notice 4: the print lines of parallel nodes may appear in a different order on your machine; that is normal.
```

**How to run** (from the project root, with `.venv` activated):

```powershell
python lesson2_edges\a_edges_graph.py
```

### 8. File 2: `lesson2_edges/b_unequal_branches.py`

**What it does:** the course graph has two branches of equal length, so `d` runs once. This extra file shows what happens when the branches are **different lengths**: with separate edges, `d` runs **twice**. The fix is to give `add_edge` a **list** of nodes, which makes `d` wait for all of them.

```
        +--> b --> bb --+
a ------+               +--> d
        +--> c ---------+
```

```python
# ============================================================
# 1. IMPORTS
# ============================================================
from IPython.display import Image, display           # Notebook-only picture tools; NOT used in this .py file
import operator                                      # operator.add is the reducer for nlist
from typing import Annotated, List, Literal, TypedDict  # Annotated, List, TypedDict are used; Literal is for later lessons
from langgraph.graph import END, START, StateGraph   # Entry/exit points and the graph builder
from langgraph.types import Command, interrupt       # For later lessons; not used yet

# ============================================================
# 2. DEFINE THE STATE
# ============================================================
class State(TypedDict):                              # The shared whiteboard
    nlist: Annotated[List[str], operator.add]        # List with a reducer, because parallel nodes write to it

# ============================================================
# 3. DEFINE THE NODES
# ============================================================
def node_a(state: State) -> State:                   # First node
    print(f"Adding 'A' to {state['nlist']}")         # Show what this node sees
    return State(nlist=["A"])                        # Add "A"

def node_b(state: State) -> State:                   # Long branch, first node
    print(f"Adding 'B' to {state['nlist']}")         # Show what this node sees
    return State(nlist=["B"])                        # Add "B"

def node_bb(state: State) -> State:                  # Long branch, second node
    print(f"Adding 'BB' to {state['nlist']}")        # Show what this node sees
    return State(nlist=["BB"])                       # Add "BB"

def node_c(state: State) -> State:                   # Short branch (only one node)
    print(f"Adding 'C' to {state['nlist']}")         # Show what this node sees
    return State(nlist=["C"])                        # Add "C"

def node_d(state: State) -> State:                   # The node that joins both branches
    print(f"Adding 'D' to {state['nlist']}")         # Show what this node sees
    return State(nlist=["D"])                        # Add "D"

# ============================================================
# 4. BUILD GRAPH 1: SEPARATE EDGES INTO "d"
# ============================================================
builder1 = StateGraph(State)                         # Create the first builder
builder1.add_node("a", node_a)                       # Register node "a"
builder1.add_node("b", node_b)                       # Register node "b"
builder1.add_node("bb", node_bb)                     # Register node "bb"
builder1.add_node("c", node_c)                       # Register node "c"
builder1.add_node("d", node_d)                       # Register node "d"
builder1.add_edge(START, "a")                        # Begin at "a"
builder1.add_edge("a", "b")                          # FAN-OUT: "a" starts "b"...
builder1.add_edge("a", "c")                          # ...and "c" in the same step
builder1.add_edge("b", "bb")                         # Long branch continues: b -> bb
builder1.add_edge("bb", "d")                         # SEPARATE edge: when "bb" finishes, "d" can run
builder1.add_edge("c", "d")                          # SEPARATE edge: when "c" finishes, "d" can run (this happens EARLIER than bb)
builder1.add_edge("d", END)                          # After "d", finish
graph1 = builder1.compile()                          # Compile graph 1

# ============================================================
# 5. BUILD GRAPH 2: ONE EDGE FROM A LIST ["bb", "c"] INTO "d"
# ============================================================
builder2 = StateGraph(State)                         # Create the second builder
builder2.add_node("a", node_a)                       # Register node "a"
builder2.add_node("b", node_b)                       # Register node "b"
builder2.add_node("bb", node_bb)                     # Register node "bb"
builder2.add_node("c", node_c)                       # Register node "c"
builder2.add_node("d", node_d)                       # Register node "d"
builder2.add_edge(START, "a")                        # Begin at "a"
builder2.add_edge("a", "b")                          # FAN-OUT: "a" starts "b"...
builder2.add_edge("a", "c")                          # ...and "c" in the same step
builder2.add_edge("b", "bb")                         # Long branch continues: b -> bb
builder2.add_edge(["bb", "c"], "d")                  # JOIN: "d" WAITS until BOTH "bb" and "c" are finished, then runs once
builder2.add_edge("d", END)                          # After "d", finish
graph2 = builder2.compile()                          # Compile graph 2

# ============================================================
# 6. RUN BOTH GRAPHS
# ============================================================
print("--- Graph 1: separate edges ---")             # Label the first run
result1 = graph1.invoke({"nlist": ["Start"]})        # Run graph 1 with a starting State
print(result1)                                       # Print its final State

print("--- Graph 2: list edge (join) ---")           # Label the second run
result2 = graph2.invoke({"nlist": ["Start"]})        # Run graph 2 with the same starting State
print(result2)                                       # Print its final State

# ============================================================
# 7. OUTPUT (checked by running it)
# ============================================================
# --- Graph 1: separate edges ---
# Adding 'A' to ['Start']
# Adding 'B' to ['Start', 'A']
# Adding 'C' to ['Start', 'A']
# Adding 'BB' to ['Start', 'A', 'B', 'C']
# Adding 'D' to ['Start', 'A', 'B', 'C']               <- the FIRST D runs in the same step as BB
# Adding 'D' to ['Start', 'A', 'B', 'C', 'BB', 'D']    <- D runs a SECOND time after BB finishes
# {'nlist': ['Start', 'A', 'B', 'C', 'BB', 'D', 'D']}  <- note the double 'D'
#
# --- Graph 2: list edge (join) ---
# Adding 'A' to ['Start']
# Adding 'B' to ['Start', 'A']
# Adding 'C' to ['Start', 'A']
# Adding 'BB' to ['Start', 'A', 'B', 'C']
# Adding 'D' to ['Start', 'A', 'B', 'C', 'BB']         <- D ran once, only after BOTH branches finished
# {'nlist': ['Start', 'A', 'B', 'C', 'BB', 'D']}
#
# Lesson: with branches of different length, use add_edge([...], "d") so "d" waits for all of them.
```

**How to run:**

```powershell
python lesson2_edges\b_unequal_branches.py
```

### 9. Which import is used where

| Import | `a_edges_graph.py` | `b_unequal_branches.py` | Later lessons |
|---|---|---|---|
| `Image`, `display` | no (notebook only) | no (notebook only) | notebooks |
| `operator` | yes (reducer) | yes (reducer) | memory and messages |
| `Annotated`, `List`, `TypedDict` | yes | yes | yes |
| `Literal` | no | no | Lesson 3 (conditional edges) |
| `END`, `START`, `StateGraph` | yes | yes | yes |
| `Command` | no | no | Lesson 3 (routing) |
| `interrupt` | no | no | Lesson 5 (human in the loop) |

### 10. Reading the diagram

```
__start__ -> a -> (b -> bb) and (c -> cc) -> d -> __end__
```

- Each box is a node, and each arrow is an edge.
- **Two arrows leaving one box** means fan-out (those targets run in parallel).
- **Two arrows entering one box** means fan-in (that node collects the branches).
- Boxes at the same "level" of the picture usually run in the same step.

### 11. Common beginner mistakes

| Mistake | What happens | Fix |
|---|---|---|
| Parallel nodes write the same key with **no reducer** | Error about multiple updates in one step | Add a reducer such as `Annotated[List[str], operator.add]` |
| Adding an edge to a node name that is not registered | Error | Call `add_node` for it first |
| A node with no edge leading **out** | The graph is invalid or stops early | Give every path an edge that reaches `END` |
| A node with no edge leading **in** | The node never runs (or the graph is invalid) | Connect it from `START` or another node |
| Expecting `b` to see what `c` wrote | `b` does not see it (same step) | Move the reading node to a later step, such as `d` |
| Branches of **different length** joined by separate edges | The join node runs more than once | Use `add_edge(["x", "y"], "d")` |
| Expecting print lines of parallel nodes in a fixed order | The order may differ | Do not rely on order inside one step |

### 12. Quick recap

| Concept | One-line meaning |
|---|---|
| Edge | An arrow that decides which node runs next |
| `add_edge("a", "b")` | After `a`, run `b` |
| `START` / `END` | Entrance and exit markers |
| Sequence | One node after another |
| Fan-out | One node starts several nodes at once |
| Fan-in | Several nodes feed one node |
| Step | A group of nodes that run together |
| Parallel nodes | Do not see each other's updates in the same step |
| Reducer | Needed when parallel nodes write the same key |
| `add_edge([...], "d")` | Make `d` wait for all listed nodes |

### 13. Exercises

1. Run `a_edges_graph.py`. Check that `B` and `C` both see only `['Initial String:', 'A']`.
2. Remove the reducer (`Annotated[..., operator.add]`) from `nlist` in `a_edges_graph.py` and run it again. You should get an error. Why does it happen?
3. Add a node `e` between `d` and `END` that adds `"E"`.
4. Add a third parallel branch `a -> x -> d` with its own node that adds `"X"`. What does the diagram look like now?
5. In `b_unequal_branches.py`, count how many times `D` appears in each graph's result.

### 14. Check yourself

1. What does an edge do, and what does it not do?
2. When one node has two edges leaving it, how do the targets run?
3. Why did `B` not see `'C'` in the printout?
4. Why does `nlist` need a reducer in this lesson, when the single-node examples in Lesson 1 did not strictly need one?
5. What does `add_edge(["bb", "c"], "d")` do differently from two separate edges?

Answers: (1) It decides which node runs next; it does no work and changes no State. (2) At the same time, in the same step. (3) `B` and `C` ran in the same step, so neither sees the other's update. (4) Two parallel nodes write `nlist` at once, and a reducer tells LangGraph how to combine both updates. (5) It makes `d` wait until all listed nodes are done, so `d` runs once.

## Lesson 3: Conditional Edges

### 1. What is a conditional edge?

In Lesson 2, every edge was **fixed**: after `a`, always go to `b`. A **conditional edge** lets the graph **decide at run time** where to go next, based on the State.

```
          +--> b --> END
a --?-----+
          +--> c --> END
          |
          +--> END
```

Think of a traffic officer at an intersection. The officer looks at the situation, then points to one road. The officer is a small Python function called a **router**.

| Fixed edge | Conditional edge |
|---|---|
| `add_edge("a", "b")` | `add_conditional_edges("a", router)` |
| Always goes to `b` | Router looks at the State and picks the next node |
| Straight line | Branches and loops |

This feature makes **if/else logic and loops** possible.

### 2. How it works: two ways to do the same job

**Way 1: a router function plus `add_conditional_edges`.** The node does its work, then a separate function decides where to go.

```
node a finishes --> router(state) --> returns "b" or "c" or END --> that node runs next
```

**Way 2: a `Command` object.** The node does its work **and** names the next node in the same `return`.

```python
return Command(update=State(nlist=[select]), goto=next_node)
```

- `update=` is the State update (what a node normally returns).
- `goto=` is the next node (what a router normally returns).

| | Way 1: Router | Way 2: `Command` |
|---|---|---|
| Who decides? | A separate function | The node itself |
| Extra line in the builder | `add_conditional_edges(...)` | none |
| State update and routing | Separate | Together in one `return` |
| Best when | Routing is a clean, separate rule | Routing depends on work the node just did |

### 3. The pieces explained

**The router function.**

```python
def conditional_edge(state: State) -> Literal["b", "c", "__end__"]:
```

- It **receives the State** and returns **the name of the next node** (a string), or `END`.
- **It is not a node.** It does not change the State. It only chooses.
- `Literal[...]` is a type hint saying "the only possible answers are these". It does not change how the code runs; it tells LangGraph and your editor where the arrows can go.
- Returning `END` means "stop the graph here".

**Why `"__end__"` inside `Literal` and not `END`.** `END` is just the text `"__end__"`. Editors (Pylance) warn when a *variable* is used inside `Literal[...]`, because `Literal` only accepts fixed values. Writing `"__end__"` removes the warning. The code works the same, and the diagram still draws correctly. Everywhere else, keep using `END`.

**Dotted lines in the diagram.** Solid arrows are fixed edges. **Dotted arrows are conditional edges**, meaning "might go here, depending on the State".

**Why the diagram shows dotted lines even when `add_conditional_edges` is commented out.** That is the `Command` version of `node_a`. Its return type, `Command[Literal["b", "c", "__end__"]]`, tells LangGraph the possible destinations, so it can draw the dotted lines. Tested without that hint: the graph still **runs correctly**, but the diagram is **wrong** (it shows only `a -> END`). The hint is for **drawing and checking**, not for running, so always include it.

### 4. How to create it

| Step | What you write | Purpose |
|---|---|---|
| 1 | State with a reducer on `nlist` | Same as Lessons 1 and 2 |
| 2 | Nodes `a`, `b`, `c` | `a` is the decision point; `b` and `c` are the two roads |
| 3 | A router function returning `Literal[...]` | Decide the next node |
| 4 | Add nodes and **fixed** edges (`START -> a`, `b -> END`, `c -> END`) | The roads that are always the same |
| 5 | `builder.add_conditional_edges("a", router)` | Attach the router to node `a` |
| 6 | `compile()` and `invoke()` | Run it |

Node `a` has **no fixed edge leading out**. The conditional edge is its only way out.

### 5. Files for this lesson

```
LangGraph-/
└── lesson3_conditional_edges/
    ├── a_conditional_edge.py       <- the course code, Way 1 (router function)
    ├── b_command_node.py           <- the course code, Way 2 (Command)
    └── c_path_map_and_loop.py      <- extras: path map, loops, recursion limit
```

Some lines are cut off in the course screenshots, so two things are my reconstructions: the exact test loop from the video, and `node_a` returning nothing in Way 1. The logic matches what is visible.

### 6. File 1: `lesson3_conditional_edges/a_conditional_edge.py`

**What it does:** node `a` does nothing. The router reads the **last item** of `nlist` and sends the graph to `b`, `c`, or the end. The script first runs four automatic tests, then starts the interactive loop from the course.

```python
# ============================================================
# 1. IMPORTS
# ============================================================
from IPython.display import Image, display           # Notebook-only picture tools; NOT used in this .py file
import operator                                      # operator.add is the reducer for nlist
from typing import Annotated, List, Literal, TypedDict  # Literal is used NOW (router return type); the rest as before
from langgraph.graph import END, START, StateGraph   # Entry/exit points and the graph builder
from langgraph.types import Command, interrupt       # Command is used in file b; interrupt is for Lesson 5

# ============================================================
# 2. DEFINE THE STATE
# ============================================================
class State(TypedDict):                              # The shared whiteboard
    nlist: Annotated[List[str], operator.add]        # A list with a reducer: every update is ADDED to the old list

# ============================================================
# 3. DEFINE THE NODES
# ============================================================
def node_a(state: State):                            # The decision-point node
    print(f"node a sees {state['nlist']}")           # Show what node a sees (added so you can follow the flow)
    return                                           # Return nothing: no State update; the router does the deciding

def node_b(state: State) -> State:                   # Road 1
    return State(nlist=["B"])                        # Add "B" to the list

def node_c(state: State) -> State:                   # Road 2
    return State(nlist=["C"])                        # Add "C" to the list

# ============================================================
# 4. DEFINE THE ROUTER (the traffic officer)
# ============================================================
def conditional_edge(state: State) -> Literal["b", "c", "__end__"]:  # Reads the State, returns the NAME of the next node (or END)
    select = state["nlist"][-1]                      # Take the LAST item of nlist (the newest message)
    if select == "b":                                # If the user typed "b"...
        return "b"                                   # ...go to node "b"
    elif select == "c":                              # If the user typed "c"...
        return "c"                                   # ...go to node "c"
    elif select == "q":                              # If the user typed "q" (quit)...
        return END                                   # ...stop the graph
    else:                                            # For any other input...
        return END                                   # ...also stop the graph

# ============================================================
# 5. BUILD THE GRAPH
# ============================================================
builder = StateGraph(State)                          # Create the builder and tell it what our State looks like

# Add nodes
builder.add_node("a", node_a)                        # Register node "a"
builder.add_node("b", node_b)                        # Register node "b"
builder.add_node("c", node_c)                        # Register node "c"

# Add edges
builder.add_edge(START, "a")                         # FIXED edge: the graph begins at "a"
builder.add_edge("b", END)                           # FIXED edge: after "b", finish
builder.add_edge("c", END)                           # FIXED edge: after "c", finish
builder.add_conditional_edges("a", conditional_edge) # CONDITIONAL edge: after "a", the router picks the next node

# Compile
graph = builder.compile()                            # Check the graph is valid and make it runnable

# ============================================================
# 6. DRAW THE GRAPH
# ============================================================
print(graph.get_graph().draw_mermaid())              # Print the diagram as text; "-.->" lines are the dotted conditional edges
# display(Image(graph.get_graph().draw_mermaid_png())) # Notebook only: draw the graph as a picture (needs internet)

# ============================================================
# 7. RUN AUTOMATIC TESTS
# ============================================================
for user in ["b", "c", "q", "x"]:                    # Try four different inputs, one after another
    print(f"--- input: {user} ---")                 # Label each test
    print(graph.invoke(State(nlist=[user])))         # Run the graph with that input as the first list item and print the final State

# ============================================================
# 8. INTERACTIVE LOOP (like the course)
# ============================================================
while True:                                          # Repeat forever until we break out
    user = input("b, c, or q to quit: ")             # Ask you to type b, c, or q
    result = graph.invoke(State(nlist=[user]))       # Run the graph with what you typed as the starting State
    print(result)                                    # Print the final State
    if user == "q":                                  # If you typed q...
        break                                        # ...leave the loop and end the program

# ============================================================
# 9. OUTPUT (checked by running it; the diagram text comes first)
# ============================================================
# --- input: b ---
# node a sees ['b']
# {'nlist': ['b', 'B']}                <- router chose "b", node b added "B"
# --- input: c ---
# node a sees ['c']
# {'nlist': ['c', 'C']}                <- router chose "c", node c added "C"
# --- input: q ---
# node a sees ['q']
# {'nlist': ['q']}                     <- router returned END, so neither b nor c ran
# --- input: x ---
# node a sees ['x']
# {'nlist': ['x']}                     <- any unknown input also ends the graph
```

**How to run** (from the project root, with `.venv` activated):

```powershell
python lesson3_conditional_edges\a_conditional_edge.py
```

The four tests run first. Then the script waits for you to type `b`, `c` or `q`.

**What to notice:** in the diagram text you will see `a -.-> b;`, `a -.-> c;` and `a -.-> __end__;`. The dotted `-.->` lines are the conditional edges.

### 7. File 2: `lesson3_conditional_edges/b_command_node.py`

**What it does:** the same behavior, but **no router function and no `add_conditional_edges`**. Node `a` decides and moves on by returning a `Command`.

```python
# ============================================================
# 1. IMPORTS
# ============================================================
from IPython.display import Image, display           # Notebook-only picture tools; NOT used in this .py file
import operator                                      # operator.add is the reducer for nlist
from typing import Annotated, List, Literal, TypedDict  # Literal is used in node_a's return type
from langgraph.graph import END, START, StateGraph   # Entry/exit points and the graph builder
from langgraph.types import Command, interrupt       # Command is used NOW; interrupt is for Lesson 5

# ============================================================
# 2. DEFINE THE STATE
# ============================================================
class State(TypedDict):                              # The shared whiteboard
    nlist: Annotated[List[str], operator.add]        # List with a reducer: updates are ADDED

# ============================================================
# 3. DEFINE THE NODES
# ============================================================
def node_a(state: State) -> Command[Literal["b", "c", "__end__"]]:  # The hint lists every node this node may jump to (used for the diagram)
    select = state["nlist"][-1]                      # Take the LAST item of nlist (the newest message)
    if select == "b":                                # If the user typed "b"...
        next_node = "b"                              # ...the next node is "b"
    elif select == "c":                              # If the user typed "c"...
        next_node = "c"                              # ...the next node is "c"
    elif select == "q":                              # If the user typed "q"...
        next_node = END                              # ...stop the graph
    else:                                            # For any other input...
        next_node = END                              # ...also stop the graph

    return Command(                                  # Return a Command: a State update AND the next node together
        update=State(nlist=[select]),                # update = what to write to the State (this ADDS select again, see the output)
        goto=next_node                               # goto = which node runs next
    )                                                # End of the Command

def node_b(state: State) -> State:                   # Road 1
    return State(nlist=["B"])                        # Add "B"

def node_c(state: State) -> State:                   # Road 2
    return State(nlist=["C"])                        # Add "C"

# ============================================================
# 4. BUILD THE GRAPH
# ============================================================
builder = StateGraph(State)                          # Create the builder
builder.add_node("a", node_a)                        # Register node "a"
builder.add_node("b", node_b)                        # Register node "b"
builder.add_node("c", node_c)                        # Register node "c"
builder.add_edge(START, "a")                         # FIXED edge: begin at "a"
builder.add_edge("b", END)                           # FIXED edge: after "b", finish
builder.add_edge("c", END)                           # FIXED edge: after "c", finish
# builder.add_conditional_edges("a", conditional_edge)  # NOT needed: node a routes itself with Command
graph = builder.compile()                            # Compile the graph

# ============================================================
# 5. DRAW THE GRAPH
# ============================================================
print(graph.get_graph().draw_mermaid())              # Still shows dotted lines from "a", because of the Literal hint on node_a

# ============================================================
# 6. RUN AUTOMATIC TESTS
# ============================================================
for user in ["b", "c", "q", "x"]:                    # Try four different inputs
    print(f"--- input: {user} ---")                 # Label each test
    print(graph.invoke(State(nlist=[user])))         # Run and print the final State

# ============================================================
# 7. OUTPUT (checked by running it; the diagram text comes first)
# ============================================================
# --- input: b ---
# {'nlist': ['b', 'b', 'B']}           <- 'b' twice: the starting 'b' plus the update that node a added
# --- input: c ---
# {'nlist': ['c', 'c', 'C']}
# --- input: q ---
# {'nlist': ['q', 'q']}                <- goto=END, so the graph stopped after node a
# --- input: x ---
# {'nlist': ['x', 'x']}
#
# Notice: compare with file a. The double 'b' appears because this node's update ADDS select again.
```

**How to run:**

```powershell
python lesson3_conditional_edges\b_command_node.py
```

**What to notice:** the result has the input **twice** (`['b', 'b', 'B']`), unlike file a. The reducer **adds** this node's `update`, and the starting `b` is still there. This is a reminder from Lesson 1: with a reducer, nothing is ever replaced.

### 8. File 3: `lesson3_conditional_edges/c_path_map_and_loop.py`

**What it does:** two ideas the course screenshots do not show but that you need:

1. **A path map**, a dictionary that translates the router's answer into a node name.
2. **A loop**: a conditional edge that points **back** at the same node, so the node repeats until a rule says stop.

```
        +-- again --+
        v           |
START --> work --?--+
                    |
                    +-- done --> END
```

```python
# ============================================================
# 1. IMPORTS
# ============================================================
import operator                                      # operator.add is the reducer for the log list
from typing import Annotated, List, Literal, TypedDict  # Literal is used for the router's return type
from langgraph.graph import END, START, StateGraph   # Entry/exit points and the graph builder

# ============================================================
# 2. DEFINE THE STATE
# ============================================================
class State(TypedDict):                              # The shared whiteboard
    count: int                                       # A counter; no reducer, so each update REPLACES it
    log: Annotated[List[str], operator.add]          # A log list; reducer, so each update is ADDED

# ============================================================
# 3. DEFINE THE NODE AND THE ROUTER
# ============================================================
def work(state: State):                              # The node that will run repeatedly
    new_count = state["count"] + 1                   # Add 1 to the counter
    print(f"work runs, count is now {new_count}")    # Show each run so you can count them
    return {"count": new_count, "log": [f"work #{new_count}"]}  # Update the counter and add a log line

def should_continue(state: State) -> Literal["again", "done"]:  # The router: answers with a LABEL, not a node name
    if state["count"] < 3:                           # If we have run fewer than 3 times...
        return "again"                               # ...say "again"
    return "done"                                    # Otherwise say "done"

# ============================================================
# 4. BUILD THE GRAPH WITH A PATH MAP
# ============================================================
builder = StateGraph(State)                          # Create the builder
builder.add_node("work", work)                       # Register the node "work"
builder.add_edge(START, "work")                      # FIXED edge: begin at "work"
builder.add_conditional_edges(                       # CONDITIONAL edge with a path map
    "work",                                          # After "work" finishes, call the router
    should_continue,                                 # The router function
    {"again": "work", "done": END},                  # PATH MAP: label "again" -> node "work" (a LOOP), label "done" -> END
)                                                    # End of the conditional edge
graph = builder.compile()                            # Compile the graph

# ============================================================
# 5. RUN THE LOOP
# ============================================================
print(graph.invoke({"count": 0, "log": []}))         # Start with count 0 and an empty log, run, print the final State

# ============================================================
# 6. A LOOP THAT NEVER STOPS (with a safety limit)
# ============================================================
def forever(state: State) -> Literal["again"]:       # A bad router that always says "again"
    return "again"                                   # Never says "done"

b2 = StateGraph(State)                               # Create a second builder
b2.add_node("work", work)                            # Register the same node
b2.add_edge(START, "work")                           # Begin at "work"
b2.add_conditional_edges("work", forever, {"again": "work"})  # Always loop back to "work"
g2 = b2.compile()                                    # Compile the graph
try:                                                 # Try to run it, but be ready for an error
    g2.invoke({"count": 0, "log": []}, {"recursion_limit": 5})  # Allow at most 5 steps (a small limit on purpose)
except Exception as e:                               # Catch the error LangGraph raises
    print(type(e).__name__)                          # Print the error's name

# ============================================================
# 7. OUTPUT (checked by running it)
# ============================================================
# work runs, count is now 1
# work runs, count is now 2
# work runs, count is now 3
# {'count': 3, 'log': ['work #1', 'work #2', 'work #3']}     <- the loop stopped by itself after 3 runs
# work runs, count is now 1
# work runs, count is now 2
# work runs, count is now 3
# work runs, count is now 4
# work runs, count is now 5
# GraphRecursionError                                        <- LangGraph stopped the endless loop at the limit of 5
```

**How to run:**

```powershell
python lesson3_conditional_edges\c_path_map_and_loop.py
```

**What to notice:**
- **A path map** lets the router return friendly labels (`"again"`, `"done"`), and the dictionary translates them into real node names.
- **The loop** is just a conditional edge that points back to an earlier node. This is the "loops" idea from Part 1.
- **The recursion limit** is a safety net. A loop that never stops raises `GraphRecursionError` instead of running forever. In the version tested, the default limit is very high (about 10,000), so a bug could print thousands of lines. That is why the demo sets a small limit of 5.

### 9. Which import is used where

| Import | File a | File b | File c | Later lessons |
|---|---|---|---|---|
| `Image`, `display` | no (notebook only) | no | not imported | notebooks |
| `operator` | yes | yes | yes | memory and messages |
| `Annotated`, `List`, `TypedDict` | yes | yes | yes | yes |
| `Literal` | yes (router type) | yes (Command type) | yes | yes |
| `END`, `START`, `StateGraph` | yes | yes | yes | yes |
| `Command` | no | **yes** | no | Lesson 5 (resume) |
| `interrupt` | no | no | no | Lesson 5 |

### 10. Common beginner mistakes

| Mistake | What happens | Fix |
|---|---|---|
| Router returns a name that is not a node | Error | Return only registered node names, or `END` |
| A fixed edge **and** a conditional edge out of the same node | The graph may go both ways | Use only one way out of a decision node |
| Forgetting the `Literal[...]` hint on a `Command` node | The graph runs, but the diagram is wrong | Always add the hint |
| Using the variable `END` inside `Literal[...]` | Pylance warning (code still runs) | Write `"__end__"` inside `Literal` |
| No way out of a loop | Endless loop, then `GraphRecursionError` | Make sure one router answer leads to `END` |
| Router tries to change the State | Changes are ignored | Only nodes (or `Command.update`) change the State |
| Using `update` in `Command` with a reducer and forgetting it adds | Duplicate values (like `'b', 'b'`) | Update only what is new |

### 11. Quick recap

| Concept | One-line meaning |
|---|---|
| Conditional edge | An edge whose destination is chosen at run time |
| Router function | Reads the State, returns the next node's name or `END` |
| `add_conditional_edges("a", router)` | Attach the router to node `a` |
| `Literal[...]` | Hint listing every possible destination |
| `END` as an answer | Stop the graph |
| Dotted arrow | A conditional edge in the diagram |
| `Command(update=..., goto=...)` | A node updates the State and chooses the next node at once |
| Path map | Dictionary translating router labels into node names |
| Loop | A conditional edge pointing back to an earlier node |
| `recursion_limit` | Safety limit that stops endless loops |

### 12. Exercises

1. Run file a and type `b`, `c`, `q` and something else. Check each result against the Output section.
2. In file a, add a third node `d` that adds `"D"`. Make the router send `"d"` to it. Update the edges.
3. In file b, change `update=State(nlist=[select])` so it no longer adds a duplicate. What does the output look like?
4. In file c, change the limit from `3` to `5`. How many times does `work` run?
5. In file c, add a node `after` that runs once after `"done"`, before `END`. Which path map entry changes?

### 13. Check yourself

1. What is the difference between `add_edge("a", "b")` and `add_conditional_edges("a", router)`?
2. Can a router function change the State?
3. Why does the course diagram still show dotted lines after `add_conditional_edges` was commented out?
4. In file b, why does the result contain `'b'` twice?
5. What stops a loop from running forever?

Answers: (1) The first always goes to `b`; the second lets the router pick the next node from the State. (2) No, only nodes (or a `Command`'s `update`) change the State; a router only chooses. (3) The node returns a `Command` whose type hint lists the possible destinations, and the diagram uses that hint. (4) The starting `'b'` is still in the list (reducer), and the node's `update` adds `'b'` again. (5) A router answer that leads to `END`, and as a safety net the recursion limit raises an error.

## Lesson 4: Memory (Checkpointers)

### 1. What is memory in LangGraph?

So far, **every `invoke` started from nothing**. The graph forgot everything when it finished. Without memory, `invoke(["b"])` then `invoke(["c"])` gives two separate results, and the second knows nothing about the first.

**Memory** means the graph **saves its State** after each step, so the next `invoke` can continue where the last one stopped. LangGraph does this with a **checkpointer**.

Think of a video game:
- The game **saves** at certain points (a **checkpoint**).
- Each player has their own **save slot** (a **thread**).
- You can **load** an old save and continue (**time travel**).

### 2. The three ideas from the course slides

| Word | Meaning | Game comparison |
|---|---|---|
| **Step** (super-step) | One round where the ready nodes run (the same "step" idea from Lesson 2) | One level of the game |
| **Checkpoint** | A saved copy of the State, taken **at the end of a step** | One save point |
| **Thread** | A collection of checkpoints that belong together | One player's save slot |

```
Step 1 runs --> State saved as checkpoint 1
Step 2 runs --> State saved as checkpoint 2
Step 3 runs --> State saved as checkpoint 3
                 all three belong to one thread
```

- The State is **given to a node at the start of a step** and **updated at the end of it**.
- At the end of each step, it is also **stored as a checkpoint**.
- A **thread** is identified by a name you choose, the **`thread_id`**.

### 3. Why is this useful? (the benefits slide)

| Benefit | In plain words |
|---|---|
| **Recover from failures** | If the program crashes, resume without losing progress |
| **Time travel** | Roll back to a known good point and continue from there |
| **Persistent state** | Data is kept even when the graph is not running |
| **Restore at any step** | Pick up from exactly where you left off |

### 4. How it works in code

Three small additions to what you already know:

```python
from langgraph.checkpoint.memory import InMemorySaver   # 1. import the checkpointer

memory = InMemorySaver()                                 # 2. create one
config = {"configurable": {"thread_id": "1"}}            # 3. pick a thread (a save slot)

graph = builder.compile(checkpointer=memory)             # 4. attach it when compiling
result = graph.invoke(input_state, config)               # 5. pass the config on EVERY invoke
```

The graph itself (nodes, edges, `Command`) is the **same** as in Lesson 3. Only these lines change.

**The most important idea:** with a checkpointer, `invoke(input)` **does not start from a blank State**. It loads the saved State of that thread, then **merges your input into it using the reducers**. That is why the course output keeps growing:

```
type b -->  ['b', 'b', 'B']
type c -->  ['b', 'b', 'B', 'c', 'c', 'C']
type b -->  ['b', 'b', 'B', 'c', 'c', 'C', 'b', 'b', 'B']
type q -->  ['b', 'b', 'B', 'c', 'c', 'C', 'b', 'b', 'B', 'q', 'q']
```

Each new input is **added** to the saved list by the `operator.add` reducer. (Reminder from Lesson 3: each letter appears twice because the node's `update` adds it again.)

> If a key has **no reducer**, the new input **replaces** that key's saved value instead. Reducers matter even more once memory is on.

### 5. Two important rules

**Rule 1: no `thread_id`, no memory.** If the graph has a checkpointer, you must pass a config with a `thread_id`. Forgetting it gives a `ValueError`.

**Rule 2: same `thread_id` means same memory.** A different `thread_id` is a fresh, separate conversation. Two users, two threads, no mixing.

### 6. `InMemorySaver` is temporary

`InMemorySaver` keeps checkpoints **in the computer's RAM**. When the program ends, **everything is gone**. For learning, that is fine. Real apps use a database-backed checkpointer (for example SQLite or Postgres) so memory survives restarts. Those come from separate packages, and the code is almost the same: only the line that creates the saver changes. The course does not need them.

### 7. Files for this lesson

```
LangGraph-/
└── lesson4_memory/
    ├── a_memory_loop.py            <- the course code (checkpointer + input loop)
    └── b_threads_and_history.py    <- extras: threads, saved state, history, time travel
```

No API key is needed. The course screenshot cuts off the top of the graph code, so the files reuse the `Command` graph from Lesson 3, which is what the output shows.

### 8. File 1: `lesson4_memory/a_memory_loop.py`

**What it does:** the Lesson 3 `Command` graph, now compiled with a checkpointer. The loop keeps asking for `b`, `c` or `q`, and the list **keeps growing across invokes**.

```python
# ============================================================
# 1. IMPORTS
# ============================================================
from IPython.display import Image, display           # Notebook-only picture tools; NOT used in this .py file
import operator                                      # operator.add is the reducer for nlist
from typing import Annotated, List, Literal, TypedDict  # Literal is used for the Command type hint
from langgraph.graph import END, START, StateGraph   # Entry/exit points and the graph builder
from langgraph.types import Command, interrupt       # Command is used NOW; interrupt is for Lesson 5
from langgraph.checkpoint.memory import InMemorySaver  # NEW: the checkpointer that saves State in memory (RAM)

# ============================================================
# 2. DEFINE THE STATE
# ============================================================
class State(TypedDict):                              # The shared whiteboard
    nlist: Annotated[List[str], operator.add]        # List with a reducer: new input is ADDED to the saved list

# ============================================================
# 3. DEFINE THE NODES (same as Lesson 3, Command version)
# ============================================================
def node_a(state: State) -> Command[Literal["b", "c", "__end__"]]:  # Decision node; the hint lists where it may jump
    select = state["nlist"][-1]                      # Take the LAST item of nlist (the newest message)
    if select == "b":                                # If the newest message is "b"...
        next_node = "b"                              # ...go to node "b"
    elif select == "c":                              # If it is "c"...
        next_node = "c"                              # ...go to node "c"
    elif select == "q":                              # If it is "q"...
        next_node = END                              # ...stop the graph
    else:                                            # For anything else...
        next_node = END                              # ...also stop the graph
    return Command(                                  # Return a State update AND the next node together
        update=State(nlist=[select]),                # Add the message to nlist again (this is why letters appear twice)
        goto=next_node                               # Which node runs next
    )                                                # End of the Command

def node_b(state: State) -> State:                   # Road 1
    return State(nlist=["B"])                        # Add "B"

def node_c(state: State) -> State:                   # Road 2
    return State(nlist=["C"])                        # Add "C"

# ============================================================
# 4. BUILD THE GRAPH
# ============================================================
builder = StateGraph(State)                          # Create the builder
builder.add_node("a", node_a)                        # Register node "a"
builder.add_node("b", node_b)                        # Register node "b"
builder.add_node("c", node_c)                        # Register node "c"
builder.add_edge(START, "a")                         # FIXED edge: begin at "a"
builder.add_edge("b", END)                           # FIXED edge: after "b", finish
builder.add_edge("c", END)                           # FIXED edge: after "c", finish

# ============================================================
# 5. ADD MEMORY (the new part of this lesson)
# ============================================================
memory = InMemorySaver()                             # Create the checkpointer; it will store a checkpoint after every step
config = {"configurable": {"thread_id": "1"}}        # Choose the thread (save slot) named "1"; same id = same memory
graph = builder.compile(checkpointer=memory)         # Compile the graph WITH the checkpointer attached

# ============================================================
# 6. RUN THE LOOP
# ============================================================
while True:                                          # Repeat until we break out
    user = input("b, c, or q to quit: ")             # Ask you to type b, c, or q
    input_state = State(nlist=[user])                # Wrap what you typed in a State
    result = graph.invoke(input_state, config)       # Run the graph; the config tells it WHICH thread's memory to use
    print(result)                                    # Print the full State (it includes everything from earlier turns)
    if result["nlist"][-1] == "q":                   # If the last item is "q"...
        print("quit")                                # ...say we are quitting
        break                                        # ...and leave the loop

# ============================================================
# 7. OUTPUT (checked by running it; type  b, c, b, q  in that order)
# ============================================================
# {'nlist': ['b', 'b', 'B']}
# {'nlist': ['b', 'b', 'B', 'c', 'c', 'C']}
# {'nlist': ['b', 'b', 'B', 'c', 'c', 'C', 'b', 'b', 'B']}
# {'nlist': ['b', 'b', 'B', 'c', 'c', 'C', 'b', 'b', 'B', 'q', 'q']}
# quit
#
# Notice: the list KEEPS GROWING across invokes. That is the memory.
# Notice: the memory is gone when the program ends, because InMemorySaver lives in RAM.
```

**How to run** (from the project root, with `.venv` activated):

```powershell
python lesson4_memory\a_memory_loop.py
```

Type `b`, `c`, `b`, `q` (pressing Enter after each). You should see the same four lines as the course screenshot.

### 9. File 2: `lesson4_memory/b_threads_and_history.py`

**What it does:** the course only shows one thread. This file adds memory vs no memory, **two separate threads**, **reading the saved State**, **the checkpoint history**, **time travel**, and the **missing `thread_id` error**.

```python
# ============================================================
# 1. IMPORTS
# ============================================================
import operator                                      # operator.add is the reducer for nlist
from typing import Annotated, List, Literal, TypedDict  # Literal is used for the Command type hint
from langgraph.graph import END, START, StateGraph   # Entry/exit points and the graph builder
from langgraph.types import Command                  # Command lets a node update the State and choose the next node
from langgraph.checkpoint.memory import InMemorySaver  # The checkpointer that saves State in memory (RAM)

# ============================================================
# 2. DEFINE THE STATE AND NODES
# ============================================================
class State(TypedDict):                              # The shared whiteboard
    nlist: Annotated[List[str], operator.add]        # List with a reducer: updates are ADDED

def node_a(state: State) -> Command[Literal["b", "c", "__end__"]]:  # Decision node
    select = state["nlist"][-1]                      # Take the LAST item of nlist
    if select == "b":                                # If it is "b"...
        next_node = "b"                              # ...go to "b"
    elif select == "c":                              # If it is "c"...
        next_node = "c"                              # ...go to "c"
    else:                                            # For "q" or anything else...
        next_node = END                              # ...stop the graph
    return Command(update=State(nlist=[select]), goto=next_node)  # Update the State and choose the next node

def node_b(state: State) -> State:                   # Road 1
    return State(nlist=["B"])                        # Add "B"

def node_c(state: State) -> State:                   # Road 2
    return State(nlist=["C"])                        # Add "C"

# ============================================================
# 3. BUILD THE BUILDER (compiled in different ways below)
# ============================================================
builder = StateGraph(State)                          # Create the builder
builder.add_node("a", node_a)                        # Register node "a"
builder.add_node("b", node_b)                        # Register node "b"
builder.add_node("c", node_c)                        # Register node "c"
builder.add_edge(START, "a")                         # Begin at "a"
builder.add_edge("b", END)                           # After "b", finish
builder.add_edge("c", END)                           # After "c", finish

# ============================================================
# 4. WITHOUT MEMORY
# ============================================================
print("--- 1. Without memory ---")                   # Section label
graph_no_memory = builder.compile()                  # Compile with NO checkpointer
print(graph_no_memory.invoke(State(nlist=["b"])))    # First run
print(graph_no_memory.invoke(State(nlist=["c"])))    # Second run: it knows NOTHING about the first one

# ============================================================
# 5. WITH MEMORY: TWO SEPARATE THREADS
# ============================================================
print("--- 2. With memory: two threads ---")         # Section label
graph = builder.compile(checkpointer=InMemorySaver())  # Compile WITH a checkpointer
thread_1 = {"configurable": {"thread_id": "1"}}      # Save slot number 1
thread_2 = {"configurable": {"thread_id": "2"}}      # Save slot number 2
print("thread 1:", graph.invoke(State(nlist=["b"]), thread_1))  # Thread 1, first message
print("thread 1:", graph.invoke(State(nlist=["c"]), thread_1))  # Thread 1, second message: it REMEMBERS the first
print("thread 2:", graph.invoke(State(nlist=["c"]), thread_2))  # Thread 2: a fresh start, no mixing with thread 1
print("thread 1:", graph.invoke(State(nlist=["q"]), thread_1))  # Back to thread 1: its memory is still there

# ============================================================
# 6. READ THE SAVED STATE
# ============================================================
print("--- 3. Read the saved state ---")             # Section label
snapshot = graph.get_state(thread_1)                 # Ask for the latest saved snapshot of thread 1
print(snapshot.values)                               # The saved State (the same as the last result)
print(snapshot.next)                                 # Which nodes would run next; () means the run is finished

# ============================================================
# 7. LOOK AT THE CHECKPOINT HISTORY
# ============================================================
print("--- 4. Checkpoint history (newest first) ---")  # Section label
history = list(graph.get_state_history(thread_1))    # Get ALL saved snapshots of thread 1 as a list
print("checkpoints:", len(history))                  # How many snapshots exist
for item in history:                                 # Go through them one by one
    print(item.metadata["step"], item.next, item.values["nlist"])  # step number, nodes still to run, saved list

# ============================================================
# 8. TIME TRAVEL
# ============================================================
print("--- 5. Time travel: continue from an earlier checkpoint ---")  # Section label
earlier = [item for item in history if item.metadata["step"] == 2][0]  # Find the snapshot at step 2 (after the first run finished)
print("going back to:", earlier.values["nlist"])     # Show what the State looked like at that point
print("new result:", graph.invoke(State(nlist=["c"]), earlier.config))  # Continue from THAT snapshot with a new input

# ============================================================
# 9. THE COMMON MISTAKE
# ============================================================
print("--- 6. Forgetting the thread_id ---")         # Section label
try:                                                 # Try to run without a config
    graph.invoke(State(nlist=["b"]))                 # No thread_id given
except Exception as e:                               # Catch the error LangGraph raises
    print(type(e).__name__)                          # Print the error's name

# ============================================================
# 10. OUTPUT (checked by running it)
# ============================================================
# --- 1. Without memory ---
# {'nlist': ['b', 'b', 'B']}
# {'nlist': ['c', 'c', 'C']}                         <- no trace of the first run
# --- 2. With memory: two threads ---
# thread 1: {'nlist': ['b', 'b', 'B']}
# thread 1: {'nlist': ['b', 'b', 'B', 'c', 'c', 'C']}   <- remembers the first message
# thread 2: {'nlist': ['c', 'c', 'C']}                  <- separate thread, fresh start
# thread 1: {'nlist': ['b', 'b', 'B', 'c', 'c', 'C', 'q', 'q']}
# --- 3. Read the saved state ---
# {'nlist': ['b', 'b', 'B', 'c', 'c', 'C', 'q', 'q']}
# ()
# --- 4. Checkpoint history (newest first) ---
# checkpoints: 11
# 9 () ['b', 'b', 'B', 'c', 'c', 'C', 'q', 'q']
# 8 ('a',) ['b', 'b', 'B', 'c', 'c', 'C', 'q']
# 7 ('__start__',) ['b', 'b', 'B', 'c', 'c', 'C']
# 6 () ['b', 'b', 'B', 'c', 'c', 'C']
# 5 ('c',) ['b', 'b', 'B', 'c', 'c']
# 4 ('a',) ['b', 'b', 'B', 'c']
# 3 ('__start__',) ['b', 'b', 'B']
# 2 () ['b', 'b', 'B']
# 1 ('b',) ['b', 'b']
# 0 ('a',) ['b']
# -1 ('__start__',) []
# --- 5. Time travel: continue from an earlier checkpoint ---
# going back to: ['b', 'b', 'B']
# new result: {'nlist': ['b', 'b', 'B', 'c', 'c', 'C']}
# --- 6. Forgetting the thread_id ---
# ValueError
```

**How to run:**

```powershell
python lesson4_memory\b_threads_and_history.py
```

**How to read the history (section 4 of the output):**
- Each line is **one checkpoint**: `step`, `next`, then the saved list.
- `next` shows the node(s) that **would run next**. `()` means the run is finished at that point.
- Read it **from the bottom up** to see the story: step `-1` is empty, step `0` has the first input `['b']` waiting for node `a`, step `1` has `a` done and `b` waiting, step `2` has `b` done and the run finished. Step `3` is when the second input (`c`) arrived, and so on.
- Lines marked `('__start__',)` are snapshots taken when a **new input** arrived.

**What to notice in the time travel part:** going back to step 2 and continuing with `c` gives `['b', 'b', 'B', 'c', 'c', 'C']`. The `q` that came later is **not** in this result, because the new run grew from the older snapshot. The original checkpoints stay in the history. One caution: the new run is now the **latest** snapshot of thread 1, so `get_state(thread_1)` would show this new branch.

### 10. Which import is used where

| Import | File a | File b | Later lessons |
|---|---|---|---|
| `Image`, `display` | no (notebook only) | not imported | notebooks |
| `operator` | yes | yes | yes |
| `Annotated`, `List`, `TypedDict` | yes | yes | yes |
| `Literal` | yes | yes | yes |
| `END`, `START`, `StateGraph` | yes | yes | yes |
| `Command` | yes | yes | Lesson 5 (resume) |
| `interrupt` | no | not imported | Lesson 5 |
| `InMemorySaver` | **yes** | **yes** | Lesson 5 (needed to pause and resume) |

`InMemorySaver` matters for the next lesson too: **pausing a graph for a human requires a checkpointer**, because the graph must save where it stopped.

### 11. Common beginner mistakes

| Mistake | What happens | Fix |
|---|---|---|
| Forgetting `checkpointer=memory` in `compile()` | No memory; every run starts fresh | Compile with `builder.compile(checkpointer=memory)` |
| Compiling with a checkpointer but not passing `config` | `ValueError` | Pass `config` with a `thread_id` on every `invoke` |
| Changing `thread_id` by accident | The graph "forgets" everything | Use the same `thread_id` for the same conversation |
| Expecting memory after restarting the program | `InMemorySaver` is empty again | Use a database-backed checkpointer for real persistence |
| Key with **no reducer** | New input **replaces** the saved value | Add a reducer to keys that should accumulate |
| Not noticing the State grows forever | Long lists, slow runs, big prompts | Plan for trimming or summarizing old messages in real apps |
| Reusing one thread for unrelated tasks | The old State leaks into the new task | Use a new `thread_id` per task or user |

### 12. Quick recap

| Concept | One-line meaning |
|---|---|
| Memory | The graph keeps its State between runs |
| Step | One round where the ready nodes run |
| Checkpoint | A saved copy of the State at the end of a step |
| Thread | A collection of checkpoints; identified by `thread_id` |
| `InMemorySaver()` | A checkpointer that saves in RAM (lost when the program ends) |
| `compile(checkpointer=memory)` | Turn memory on |
| `config = {"configurable": {"thread_id": "1"}}` | Choose which thread's memory to use |
| `graph.invoke(input, config)` | Run using that thread's saved State |
| Input with memory | Merged into the saved State by the reducers |
| `get_state(config)` | Read the latest saved snapshot |
| `get_state_history(config)` | List every saved snapshot of a thread |
| Time travel | Continue from an earlier checkpoint |

### 13. Exercises

1. Run `a_memory_loop.py` and type `b`, `c`, `b`, `q`. Compare with the course screenshot.
2. Stop the program and run it again. Is the old list still there? Why or why not?
3. In file a, change `thread_id` from `"1"` to `"2"` halfway through (use two configs). What happens to the list?
4. In `b_threads_and_history.py`, remove the reducer from `nlist` (`nlist: List[str]`). What does the second `thread 1` result look like now, and why?
5. Use `get_state_history` to find the checkpoint at step `5` and continue from it with the input `b`. What is the result?

### 14. Check yourself

1. What is a checkpoint, and when is it saved?
2. What is a thread, and how do you choose one?
3. Why does the list keep growing in the course output?
4. What happens if you compile with a checkpointer and call `invoke` without a `thread_id`?
5. Why is `InMemorySaver` not enough for a real app?

Answers: (1) A saved copy of the State, taken at the end of each step. (2) A collection of checkpoints that belong together; you choose it with `config = {"configurable": {"thread_id": "..."}}`. (3) The saved State is loaded on each `invoke`, and the new input is added to it by the `operator.add` reducer. (4) You get a `ValueError`. (5) It stores everything in RAM, so the memory disappears when the program ends.

## Lesson 5: Interrupt, Human in the Loop

### 1. What is "human in the loop"?

Until now, a graph ran from `START` to `END` on its own. But some situations need a **person to decide** before the graph continues:

- "This input looks strange. Should we continue?"
- "I'm about to send $500. Do you approve?"
- "Is this draft good enough to send?"

**`interrupt()` pauses the graph in the middle of a node, waits for a human answer, and then continues.**

```
Running  -->  Interrupt for input  -->  Suspend while waiting (Zzzz)  -->  Resume
```

Think of a bank employee processing a form. A large transfer needs the manager's signature. The employee **stops**, puts the form on the manager's desk, and **waits**. When the manager signs, the employee **continues from that step**.

### 2. How it works

Two pieces work together:

| Piece | Job |
|---|---|
| `interrupt(question)` | Inside a node: **pause here** and hand `question` to the outside world |
| `Command(resume=answer)` | Outside the graph: **continue**, handing `answer` back to the node |

The flow, step by step:

1. You call `graph.invoke(input, config)`.
2. A node reaches `interrupt("Unexpected input 'p'")`.
3. The graph **stops** and **saves its State** as a checkpoint (Lesson 4 at work).
4. `invoke` returns a result that contains a special key, `'__interrupt__'`, holding your question.
5. Your program shows the question to a human and collects an answer.
6. You call `graph.invoke(Command(resume=answer), config)` with the **same `thread_id`**.
7. The graph loads the checkpoint and **continues**. The `interrupt(...)` line now **returns `answer`**, so the node carries on.

```python
admin = interrupt("Unexpected input 'p'")   # first time: PAUSES the graph
                                            # after resume: returns the human's answer
```

### 3. The checkpointer is required

A paused graph must **remember where it stopped**, and only a checkpointer can do that. So you need the same three things as in Lesson 4:

```python
memory = InMemorySaver()
config = {"configurable": {"thread_id": "1"}}
graph = builder.compile(checkpointer=memory)
```

Tested without a checkpointer: the first `invoke` seems to pause (it even returns `__interrupt__`), but the **resume fails with a `RuntimeError`**. Nothing was saved, so there is nothing to continue from.

### 4. The most important surprise: the node runs again from the start

```
Entered 'a' node          <- first run, hits interrupt, pauses
...
Entered 'a' node          <- printed AGAIN after resume
continue
```

When you resume, the node **starts again from its first line**. It does **not** continue from the middle.

What happens on the second run: the code before `interrupt()` runs again, but when execution reaches `interrupt(...)`, it **does not pause this time**. It immediately returns the human's answer, and the node continues normally.

**Rule: code placed before `interrupt()` runs twice.** So that code should be safe to repeat:

| Before `interrupt()` | Safe? |
|---|---|
| Reading the State, computing values, printing | Safe |
| Sending an email, charging a card, writing to a database | **Not safe**: it would happen twice |

Put risky actions **after** the `interrupt()` (or in a separate node after the approval step).

### 5. Reading the `__interrupt__` result

When the graph pauses, `invoke` returns something like:

```python
{'nlist': ['b', 'b', 'B', 'p'],
 '__interrupt__': [Interrupt(value="Unexpected input 'p'", id='be8e...', ...)]}
```

- `'__interrupt__'` in the result means **"the graph is paused"**.
- `result['__interrupt__'][-1].value` is **the question** you passed to `interrupt(...)`. It can be a string, or something richer like a dictionary (file c).
- The State shown is the saved State at the pause.

The loop checks for this key:

```python
if "__interrupt__" in result:                   # did the graph pause?
    msg = result["__interrupt__"][-1].value     # get the question
    human = input(f"\n{msg}: ")                 # ask the human
    result = graph.invoke(Command(resume=human), config)   # resume with the answer
```

### 6. Files for this lesson

```
LangGraph-/
└── lesson5_interrupt/
    ├── a_interrupt_loop.py        <- the course code (interrupt + resume loop)
    ├── b_pause_and_resume.py      <- extras: inspect a paused graph, node re-runs, no checkpointer
    └── c_approval_example.py      <- extra: a real "approve before acting" workflow
```

No API key is needed. The course screenshots cut off a few lines, so the graph-building code is reused from Lesson 4, which matches the diagram shown in the course.

### 7. File 1: `lesson5_interrupt/a_interrupt_loop.py`

**What it does:** the Lesson 4 graph, but node `a` now **asks a human** when it sees an input other than `b`, `c` or `q`. The loop detects the pause, asks you, and resumes.

```python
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
```

**How to run** (from the project root, with `.venv` activated):

```powershell
python lesson5_interrupt\a_interrupt_loop.py
```

Type `b`, then `p`, then `continue`, then `p`, then `stop`, pressing Enter after each.

**What to notice:**
- `Entered 'a' node` appears **twice** for a paused input: once before the pause and once after the resume.
- Typing `continue` sends the graph to `b`, so you get `'p', 'p', 'B'`.
- Typing anything else (like `stop`) makes the node record `'q'` and end the graph, so the loop quits.

### 8. File 2: `lesson5_interrupt/b_pause_and_resume.py`

**What it does:** the course only shows the interactive loop. This file **scripts** every step, so you can see exactly what a paused graph looks like from the outside: the result, the saved State, where it is waiting, the node re-running, and what happens without a checkpointer. No typing needed.

```python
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
```

**How to run:**

```powershell
python lesson5_interrupt\b_pause_and_resume.py
```

**What to notice:**
- A paused graph is just a **saved State plus a pointer**: `get_state(...).next` shows `('a',)`, the node that is waiting.
- After the resume, `next` becomes `()`, meaning nothing is waiting.
- In section 5 the marker line `[node a starts]` appears **twice** for one input. That is the "node runs again from the start" rule.
- In section 6 the graph **looks** paused but cannot be resumed, because nothing was saved.

### 9. File 3: `lesson5_interrupt/c_approval_example.py`

**What it does:** a small, realistic pattern: **draft an action, ask a human to approve, then do it or cancel it.** The risky action is in a **separate node after** the approval, which follows the safety rule from section 4.

```
START --> write_draft --> approval --(yes)--> execute --> END
                             |
                             +-------(no)---> cancel ---> END
```

```python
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
```

**How to run:**

```powershell
python lesson5_interrupt\c_approval_example.py
```

**What to notice:**
- `interrupt(...)` can send a **dictionary**, so a real app could show the question and the action nicely in a UI.
- While paused, `status` is still `drafted`. The risky action **has not happened yet**.
- The approval node re-runs from its start on resume, but it has **no side effects before `interrupt`**, so that is safe.

### 10. Which import is used where

| Import | File a | File b | File c | Notes |
|---|---|---|---|---|
| `Image`, `display` | no (notebook only) | not imported | not imported | notebooks |
| `operator`, `Annotated`, `List` | yes | yes | no | reducer on `nlist` |
| `Literal` | yes | yes | yes | `Command` type hints |
| `TypedDict` | yes | yes | yes | State |
| `END`, `START`, `StateGraph` | yes | yes | yes | graph building |
| `Command` | yes | yes | yes | routing **and** `resume=` |
| `interrupt` | **yes** | **yes** | **yes** | **first real use** |
| `InMemorySaver` | yes | yes | yes | required for pausing |

### 11. Common beginner mistakes

| Mistake | What happens | Fix |
|---|---|---|
| No checkpointer | The pause cannot be resumed (`RuntimeError`) | Compile with `checkpointer=...` |
| Resuming with a different `thread_id` | LangGraph cannot find the paused graph | Use the **same** config for the pause and the resume |
| Resuming with `invoke(State(...))` instead of `Command(resume=...)` | You start a **new run**, not a resume | Use `Command(resume=answer)` |
| Risky code **before** `interrupt()` | It runs twice (once per run of the node) | Put risky actions **after** the approval, ideally in a separate node |
| Not checking `'__interrupt__' in result` | Your program treats a paused result as finished | Always check for the key after `invoke` |
| Expecting the node to continue from the middle | It starts again from the top | Remember: code before `interrupt()` runs again, then `interrupt()` returns the answer |
| Forgetting that `invoke` returns while paused | The program seems to "end" | A paused graph returns normally; you must resume it yourself |

### 12. Quick recap

| Concept | One-line meaning |
|---|---|
| Human in the loop | A person decides something while the graph is running |
| `interrupt(value)` | Pause the graph here and send `value` out |
| `'__interrupt__'` | Key in the result that says "paused" and holds the question |
| `Command(resume=answer)` | Continue the paused graph with the human's answer |
| Checkpointer | Required: it saves the State at the pause |
| Same `thread_id` | Required to resume the right paused graph |
| Node re-run | The node restarts from its first line on resume |
| `get_state(config).next` | Which node is waiting (`()` means none) |
| Safe pattern | Approve in one node, act in the next node |

### 13. Exercises

1. Run file a and type `b`, `p`, `continue`, `p`, `stop`. Compare with the output above.
2. In file a, add a third answer: if the human types `"c"`, send the graph to node `c`. Test it.
3. In file b, change the `interrupt` question to a dictionary like `{"question": "...", "input": select}` and print the question's fields.
4. In file c, add an `"edit"` answer that changes `message` to something new before executing.
5. In file b, add a `print("sending email")` **before** the `interrupt(...)` line. How many times does it print for one paused input? Why?

### 14. Check yourself

1. What does `interrupt()` do, and what does it return after the resume?
2. How do you resume a paused graph?
3. Why is a checkpointer required for `interrupt`?
4. Why does `Entered 'a' node` print twice for one unexpected input?
5. Where should a risky action (like sending money) go: before or after the `interrupt()` call?

Answers: (1) It pauses the graph and sends a value out; after the resume it returns the human's answer. (2) Call `graph.invoke(Command(resume=answer), config)` with the same `thread_id`. (3) The graph must save where it stopped so it can continue later. (4) On resume, the node starts again from its first line; this time `interrupt()` returns the answer instead of pausing. (5) After it, ideally in a separate node, because code before the `interrupt()` runs twice.

## Lesson 6: Application

*To be added.*
