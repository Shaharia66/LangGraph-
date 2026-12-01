# Lesson 6: Application — Email Support Workflow (Project Guide)

This guide builds the **Email Support Workflow** from your Lesson 6 slide. It uses **everything from Lessons 1 to 5** in one project: state, nodes, serial, parallel and conditional edges, memory, and interrupt.

It is a **separate file**. Your main `README.md` is not changed. The same project is also in the zip `email_support_agent.zip`.

**What comes from your course screenshots and what I designed:**
- From your screenshots: the workflow diagram, the `EmailClassification` and `EmailAgentState` fields, and the `classify_intent` node (structured output, the prompt, `return {"classification": ...}`).
- Designed by me (following the diagram): all other nodes, the routing rules, the fake data, the offline test model, and the files around them.

---

## 1. What we are building

A customer sends a support email. The workflow:

1. **reads** the email and looks up the customer,
2. asks the **LLM (Gemini)** to classify it (intent, urgency, topic, summary),
3. **routes** it: create a bug ticket, search the documentation, or both at the same time,
4. asks the LLM to **write a draft reply**,
5. **pauses for a human** when the email is urgent or about billing,
6. **sends** the reply (simulated).

```mermaid
flowchart TD
    start([__start__]) --> read_email
    read_email --> classify_intent
    classify_intent -.->|bug| bug_tracking
    classify_intent -.->|bug, question, feature| search_documentation
    classify_intent -.->|billing, complex| write_response
    bug_tracking --> write_response
    search_documentation --> write_response
    write_response -.->|urgent, billing, complex| human_review
    write_response -.->|everything else| send_reply
    human_review -.->|approved| send_reply
    human_review -.->|rejected| finish([__end__])
    send_reply --> finish
```

Solid arrows are fixed edges. Dotted arrows are conditional edges (decided at run time).

### The four sample emails and their paths

| Sample | Email says | Intent / urgency | Nodes that run | Human review? | Result |
|---|---|---|---|---|---|
| `bug` | Production app crashes, urgent | bug / critical | read, classify, **bug_tracking + search_documentation (parallel)**, write_response, human_review, send_reply | Yes | sent (if approved) |
| `question` | How do I reset my password? | question / low | read, classify, search_documentation, write_response, send_reply | No | sent |
| `billing` | Charged twice, refund please | billing / medium | read, classify, write_response, human_review, send_reply | Yes | sent (if approved) |
| `feature` | Please add dark mode | feature / low | read, classify, search_documentation, write_response, send_reply | No | sent |

---

## 2. Which lesson is used where

| Lesson | Idea | Where it appears in this project |
|---|---|---|
| 1 Nodes | State and nodes | `state.py`, every function in `nodes.py` |
| 2 Edges | Serial, parallel, fan-in | `read_email -> classify_intent` (serial); `bug_tracking` and `search_documentation` run together (parallel); both feed `write_response` (fan-in) |
| 3 Conditional edges | Routing with `Command` | `classify_intent`, `write_response`, `human_review` choose the next node |
| 4 Memory | Checkpointer and thread | `InMemorySaver` in `graph.py`; `thread_id` = `email_id` in `main.py` |
| 5 Interrupt | Human in the loop | `human_review` pauses; `main.py` resumes with `Command(resume=...)` |

---

## 3. Set up the project

### Step 1: Put the project in your course folder

Download `email_support_agent.zip`, then from your repo root (`D:\Course2\LangGraph-`):

```powershell
mkdir lesson6_application                                                   # folder for this lesson
Expand-Archive -Path "$HOME\Downloads\email_support_agent.zip" -DestinationPath lesson6_application   # unzip into it
```

You get:

```
LangGraph-/
└── lesson6_application/
    └── email_support_agent/
        ├── requirements.txt
        ├── .env.example
        ├── .gitignore
        ├── state.py
        ├── data.py
        ├── samples.py
        ├── fake_llm.py
        ├── llm.py
        ├── nodes.py
        ├── graph.py
        ├── main.py
        └── test_workflow.py
```

### Step 2: Use your existing virtual environment

```powershell
.\.venv\Scripts\Activate.ps1                       # skip if the prompt already starts with (.venv)
pip install -r lesson6_application\email_support_agent\requirements.txt
```

This needs `langgraph`, `langchain-google-genai` and `python-dotenv`. You probably have them already.

### Step 3: Add your Gemini key (skip this if you only want to use the fake model)

Either reuse the `.env` in your repo root (it already has `GOOGLE_API_KEY`), or create one inside the project:

```powershell
cd lesson6_application\email_support_agent
Copy-Item .env.example .env
```

Then edit `.env`:

```
GOOGLE_API_KEY=your-real-key
GEMINI_MODEL=gemini-2.5-flash
USE_FAKE_LLM=0
LANGSMITH_TRACING=false
```

The project finds a `.env` in its own folder **or in any parent folder** (I tested this), so your root `.env` works without copying.

### Step 4: Test with no API key first

The fake model needs no key, no internet, and uses no quota:

```powershell
cd lesson6_application\email_support_agent
python test_workflow.py
```

Expected: a list of `PASS` lines and `All tests passed.`

### Step 5: Run the real workflow

```powershell
python main.py bug           # parallel nodes + human review
python main.py question      # docs only, no review
python main.py billing       # human review, no search
python main.py feature       # docs only, no review
```

To force the fake model in the current terminal: `$env:USE_FAKE_LLM="1"`. To use Gemini again: `$env:USE_FAKE_LLM="0"` (or set it in `.env`).

---

## 4. The files and why each one exists

| File | Why I made it |
|---|---|
| `state.py` | The shared whiteboard. Every node reads and writes these fields, so it must be defined first and in one place. |
| `data.py` | Fake documentation and a fake customer database. Real systems (CRM, search) are replaced by two small dictionaries so the project runs anywhere. |
| `samples.py` | Four test emails, one for each path through the graph. Makes it easy to try every route. |
| `fake_llm.py` | An offline stand-in for Gemini using simple keyword rules. It lets you test the whole workflow without a key, without internet, and without using free-tier quota. |
| `llm.py` | The single place that decides which model is used (Gemini or the fake). The nodes never need to know. |
| `nodes.py` | All seven node functions. The actual work of the workflow. |
| `graph.py` | Builds and compiles the graph: registers nodes, adds the fixed edges, attaches the checkpointer. |
| `main.py` | Runs one sample email. It handles the pause: shows the draft to you, asks approve / edit / reject, and resumes. |
| `test_workflow.py` | Scripted tests (no typing). Proves every path works and that `write_response` runs exactly once in the parallel case. |
| `requirements.txt` | The three packages the project needs. |
| `.env.example` | Template for your key and settings. Safe to upload to git (the real `.env` is not). |
| `.gitignore` | Keeps `.env`, `.venv` and cache files out of git. |

---

## 5. The code, file by file

### 5.1 `state.py`: the State

**Why:** every node communicates only through the State. Defining it first tells you what the workflow knows at each moment.

```python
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
```

**Why each field exists:**

| Field | Written by | Read by | Why it is needed |
|---|---|---|---|
| `email_content`, `sender_email`, `email_id` | you (the input) | classify, write_response, human_review, send_reply | The raw email. `email_id` also becomes the `thread_id` (memory slot). |
| `classification` | `classify_intent` | search_documentation, write_response, human_review | The LLM's structured answer. It drives every routing decision after it. |
| `customer_history` | `read_email` | write_response | Lets the draft use what we know about the customer (tier, past tickets). |
| `ticket_id` | `bug_tracking` | write_response | So the reply can mention the ticket number. |
| `search_results` | `search_documentation` | write_response | The documentation the draft should be based on. |
| `draft_response` | `write_response` (and `human_review` if edited) | human_review, send_reply | The reply text. It is shown to the human and sent at the end. |
| `reply_status` | `human_review` (rejected) or `send_reply` (sent) | main.py | Added by me so you can see the final outcome. |

**Design notes:**
- **`| None`** means "not filled in yet". A path that skips a node leaves that field empty (for example, a `question` email never gets a `ticket_id`).
- **`initial_state()`** fills every key with `None`, so nodes can read any key safely.
- **No reducers.** Every key has a single writer, so "replace" (the default from Lesson 1) is exactly what we want. In the parallel step, `bug_tracking` writes `ticket_id` and `search_documentation` writes `search_results`: different keys, so they never clash. If two parallel nodes wrote the **same** key, it would need a reducer (Lesson 2).
- **`EmailClassification` uses `Literal`** so the LLM can only answer with allowed values.

### 5.2 `data.py`: fake data

**Why:** a real project would call a documentation search and a CRM. These dictionaries replace both so nothing external is needed.

```python
"""Fake data that stands in for real systems (documentation search and customer database)."""

# keyword -> documentation snippet
DOCS = {
    "password": "Docs: To reset your password, open Settings > Security > Reset password.",
    "export": "Docs: Reports can be exported as CSV or PDF from the Reports page.",
    "report": "Docs: Large reports are generated in the background and can take a few minutes.",
    "dark mode": "Docs: Upcoming features are listed on the public roadmap page.",
}

# sender email -> customer record
CUSTOMERS = {
    "alice@acme.com": {"tier": "premium", "previous_tickets": 3},
    "bob@example.com": {"tier": "standard", "previous_tickets": 0},
    "carol@example.com": {"tier": "standard", "previous_tickets": 1},
    "dave@example.com": {"tier": "standard", "previous_tickets": 0},
}

DEFAULT_CUSTOMER = {"tier": "standard", "previous_tickets": 0}
```

### 5.3 `samples.py`: test emails

**Why:** one email per route, so you can watch each path.

```python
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
```

### 5.4 `fake_llm.py`: offline model

**Why:** the free Gemini key has request limits, and tests should not depend on the internet. This class has the same two methods the nodes use (`with_structured_output(...)` and `invoke(...)`), with simple keyword rules inside. **It is only for testing.** Its replies say `[offline fake draft]` so you never mistake them for Gemini.

```python
"""Offline stand-in for Gemini, so the workflow runs without an API key (USE_FAKE_LLM=1)."""
import re
from types import SimpleNamespace


class _FakeStructured:
    """Imitates llm.with_structured_output(EmailClassification) using simple keyword rules."""

    def invoke(self, prompt: str) -> dict:
        match = re.search(r"Email:(.*?)From:", prompt, re.S)
        text = (match.group(1) if match else prompt).lower()

        if any(w in text for w in ("crash", "error", "bug", "broken")):
            intent = "bug"
        elif any(w in text for w in ("charged", "refund", "invoice", "billing")):
            intent = "billing"
        elif any(w in text for w in ("feature", "would be great", "please add")):
            intent = "feature"
        elif "how do i" in text or "?" in text:
            intent = "question"
        else:
            intent = "complex"

        if any(w in text for w in ("urgent", "immediately", "asap", "outage")):
            urgency = "critical"
        elif intent in ("bug", "billing"):
            urgency = "medium"
        else:
            urgency = "low"

        topic = next((w for w in ("export", "password", "invoice", "dark mode") if w in text), "general")
        summary = " ".join(text.split())[:60]
        return {"intent": intent, "urgency": urgency, "topic": topic, "summary": summary}


class FakeLLM:
    """Imitates the two Gemini calls we use: with_structured_output(...) and invoke(...)."""

    def with_structured_output(self, schema):
        return _FakeStructured()

    def invoke(self, prompt: str):
        ticket = re.search(r"Ticket ID: (\S+)", prompt)
        lines = ["Hello,", "", "Thank you for contacting support. [offline fake draft]"]
        if ticket:
            lines.append(f"We have opened ticket {ticket.group(1)} for you.")
        if "Documentation:" in prompt:
            lines.append("Please see the documentation we found for this topic.")
        lines += ["", "Best regards,", "Support Team"]
        return SimpleNamespace(content="\n".join(lines))
```

### 5.5 `llm.py`: which model to use

**Why:** one switch for the whole project. `USE_FAKE_LLM=1` gives the fake model; otherwise you get Gemini. The model name comes from `.env` (`GEMINI_MODEL`), so if Google renames a model you only edit `.env`.

```python
"""One place that decides which model the workflow uses."""
import os

from dotenv import load_dotenv

load_dotenv()  # reads GOOGLE_API_KEY, GEMINI_MODEL, USE_FAKE_LLM from the .env file


def get_llm():
    """Return the fake model (no key needed) or the real Gemini model."""
    if os.getenv("USE_FAKE_LLM") == "1":
        from fake_llm import FakeLLM
        return FakeLLM()

    from langchain_google_genai import ChatGoogleGenerativeAI
    return ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        temperature=0,
    )
```

### 5.6 `nodes.py`: the seven nodes

**Why:** this is the actual workflow logic. Each function does one job, as in Lesson 1.

```python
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
```

**Why each node is needed:**

| Node | Job | Reads | Writes | Next node | Why it exists |
|---|---|---|---|---|---|
| `read_email` | Load the customer record | `sender_email` | `customer_history` | `classify_intent` (fixed edge) | Gives later nodes customer context. In a real system it would also parse the raw email. |
| `classify_intent` | LLM classifies, then routes | `email_content`, `sender_email` | `classification` | `bug_tracking` **and** `search_documentation` (bug), `search_documentation` (question, feature), or `write_response` (billing, complex) | The decision point of the whole workflow. Returning a **list** in `goto` starts two nodes at once (parallel). |
| `bug_tracking` | Create a ticket | nothing | `ticket_id` | `write_response` (fixed edge) | Bugs need a tracked ticket. Simulated with a random id. |
| `search_documentation` | Find docs | `classification`, `email_content` | `search_results` | `write_response` (fixed edge) | Gives the draft real material to answer from. |
| `write_response` | LLM drafts the reply, then routes | everything collected so far | `draft_response` | `human_review` (urgent, billing, complex) or `send_reply` | Collects all branches (fan-in). The routing rule decides whether a human must look first. |
| `human_review` | Pause for a person | `draft_response`, `classification` | `draft_response` (if edited), `reply_status` (if rejected) | `send_reply` (approved) or `END` (rejected) | The safety gate (Lesson 5). Nothing risky happens before the `interrupt()`, because this node runs again from its first line after the resume. |
| `send_reply` | Send the reply (simulated) | `sender_email` | `reply_status` | `END` (fixed edge) | The risky action sits in its **own node, after** the approval, so it can only run once and only after approval. |

### 5.7 `graph.py`: build the graph

**Why:** keeps graph wiring separate from node logic, so you can see the whole shape in about 20 lines.

```python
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
```

**Notes:**
- **Only five fixed edges.** `classify_intent`, `write_response` and `human_review` route themselves with `Command`, so they need no `add_conditional_edges`. Their `Literal[...]` type hints are what make the dotted arrows appear in the diagram.
- **Two separate edges into `write_response`, not one list edge.** A list edge such as `add_edge(["bug_tracking", "search_documentation"], "write_response")` waits for **both** nodes. For a `question` email `bug_tracking` never runs, so `write_response` would never run. With two separate edges it starts when either parent finishes. In the `bug` case both parents finish in the same step, so `write_response` still runs **once** (the test checks this).
- **The checkpointer is required.** Without it, `interrupt()` cannot pause and resume (Lesson 5).

### 5.8 `main.py`: run an email and handle the pause

**Why:** the graph returns control to your program whenever it pauses. `main.py` is that program: it starts the graph, notices `__interrupt__`, asks you, and resumes. It uses `email_id` as the `thread_id`, so each email has its own memory.

```python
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
```

### 5.9 `test_workflow.py`: scripted tests

**Why:** proves every route works without typing and without an API key. It also checks the subtle case: in the parallel `bug` path, `write_response` runs exactly once.

```python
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
```

### 5.10 Small files

`requirements.txt`:

```text
langgraph
langchain-google-genai
python-dotenv
```

`.env.example`:

```text
# Copy this file to ".env" and fill in your real key.
# Never upload ".env" to git.

# Free key from Google AI Studio (aistudio.google.com)
GOOGLE_API_KEY=your-google-key-here

# Model name (change it if Google AI Studio lists a different one for your key)
GEMINI_MODEL=gemini-2.5-flash

# Set to 1 to run WITHOUT any API key, using the offline fake model
USE_FAKE_LLM=0

# Keep tracing off unless you have a real LangSmith key
LANGSMITH_TRACING=false
```

`.gitignore`:

```text
.venv/
.env
__pycache__/
*.pyc
```

---

## 6. How one email flows (the `bug` sample, step by step)

| Step | Node(s) | What happens |
|---|---|---|
| 1 | `read_email` | Loads the customer record into `customer_history`. |
| 2 | `classify_intent` | Gemini returns `intent=bug, urgency=critical`. It routes to **two** nodes. |
| 3 | `bug_tracking` and `search_documentation` | Run **together** (parallel). They write different keys, so there is no clash. |
| 4 | `write_response` | Runs **once**, after both parents finished. Drafts the reply using the ticket, the docs and the customer record. Urgency is critical, so it routes to `human_review`. |
| 5 | `human_review` | Calls `interrupt(...)`. The graph **pauses** and the State is saved by the checkpointer. `invoke` returns a result containing `__interrupt__`. |
| (you) | `main.py` | Shows the draft and asks: approve, edit, or reject. |
| 6 | `human_review` again | `main.py` resumes with `Command(resume=...)`. The node starts from its first line; this time `interrupt()` returns your answer. |
| 7 | `send_reply` | Runs only if approved. Sets `reply_status = "sent"`. Then `END`. |

---

## 7. Expected output (with the offline fake model)

I ran every sample and the tests with the fake model. **With Gemini, the draft wording will be different**, and the order of the two parallel log lines (`bug_tracking`, `search_documentation`) can swap. The ticket number is random.

**`python test_workflow.py`:**

```
--- 1. question: docs only, no review ---
PASS  no interrupt
PASS  no ticket created
PASS  docs found
PASS  reply sent
--- 2. bug: parallel nodes, then review, approve ---
PASS  paused for review
PASS  ticket created
PASS  docs found
PASS  write_response ran exactly once
[human_review] approved
[send_reply] sending reply to alice@acme.com
PASS  reply sent after approval
--- 3. bug: reject ---
[human_review] rejected
PASS  rejected
--- 4. billing: no search, edit the draft ---
PASS  paused for review
PASS  no search for billing
[human_review] approved
[send_reply] sending reply to carol@example.com
PASS  edited text is used
PASS  reply sent
--- 5. feature: docs only, no review ---
PASS  no interrupt
PASS  reply sent

All tests passed.
```

**`python main.py bug`** (you type `approve`):

```
##### Sample: bug #####
[read_email] email-001 from alice@acme.com
[classify_intent] intent=bug, urgency=critical
[bug_tracking] created BUG-8CC996
[search_documentation] found 2 result(s)
[write_response] draft ready, next step: human_review

=== HUMAN REVIEW NEEDED ===
From:    alice@acme.com
Intent:  bug   Urgency: critical
Email:   Our production app crashes with error 500 when we export reports. This is urgent, please help immediately.

Draft reply:
Hello,

Thank you for contacting support. [offline fake draft]
We have opened ticket BUG-8CC996 for you.
Please see the documentation we found for this topic.

Best regards,
Support Team

Your decision (approve / edit / reject): approve
[human_review] approved
[send_reply] sending reply to alice@acme.com

=== FINAL ===
status: sent
reply : Hello, ...
```

**`python main.py question`** (no pause):

```
##### Sample: question #####
[read_email] email-002 from bob@example.com
[classify_intent] intent=question, urgency=low
[search_documentation] found 1 result(s)
[write_response] draft ready, next step: send_reply
[send_reply] sending reply to bob@example.com

=== FINAL ===
status: sent
```

**`python main.py billing`** (you type `edit`, then a new reply):

```
##### Sample: billing #####
[read_email] email-003 from carol@example.com
[classify_intent] intent=billing, urgency=medium
[write_response] draft ready, next step: human_review

=== HUMAN REVIEW NEEDED ===
...
Your decision (approve / edit / reject): edit
Type the new reply (one line): We have refunded the extra charge today.
[human_review] approved
[send_reply] sending reply to carol@example.com

=== FINAL ===
status: sent
reply : We have refunded the extra charge today.
```

**`python main.py feature`** (no pause):

```
##### Sample: feature #####
[read_email] email-004 from dave@example.com
[classify_intent] intent=feature, urgency=low
[search_documentation] found 1 result(s)
[write_response] draft ready, next step: send_reply
[send_reply] sending reply to dave@example.com

=== FINAL ===
status: sent
```

Type `reject` in the bug sample to see `status: rejected by human` and no `send_reply` line.

**What I could not test:** the real Gemini calls. My test environment cannot reach Google, so the two LLM calls (`with_structured_output` and `invoke`) were tested only with the fake model. If Gemini gives an error, send me the full error text and I will adjust the code.

---

## 8. Design decisions in one place

| Decision | Reason |
|---|---|
| LLM is used for only two jobs (classify, draft) | Each email makes **2 Gemini calls**, which keeps you well inside the free tier. Ticket creation and doc search are simulated. |
| `Command` for routing inside nodes | The node that knows the answer also chooses the next step (Lesson 3). Fewer lines in `graph.py`. |
| Parallel start with `goto=[...]` | Bug emails need a ticket **and** documentation; both are independent, so they run together (Lesson 2). |
| Risky action in its own node after approval | The node that calls `interrupt()` re-runs from the top on resume, so nothing risky may sit before it (Lesson 5). |
| `thread_id = email_id` | One memory slot per email. Two emails never mix (Lesson 4). |
| `InMemorySaver` | Fine for learning. The memory disappears when the program ends. A real app would use a database-backed checkpointer. |
| Fake model switch | Deterministic tests and zero quota use. |

---

## 9. Common problems

| Problem | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: langchain_google_genai` | Package not installed in this `.venv` | `pip install -r requirements.txt` |
| Error mentioning API key or credentials | `GOOGLE_API_KEY` missing | Add it to `.env` (project folder or repo root) |
| `429`, quota, or "resource exhausted" | Free-tier limit reached | Wait a minute, or run with `USE_FAKE_LLM=1` |
| "model not found" | The model name changed | Set `GEMINI_MODEL` in `.env` to a name Google AI Studio lists for your key |
| `ValueError` about `thread_id` | `invoke` called without a config | Pass `config` on every call (`main.py` already does) |
| The program ends right after the draft | You treated a paused result as finished | Check `"__interrupt__" in result` and resume (`main.py` already does) |
| A DLL "blocked by Application Control" error | Windows Smart App Control (you saw this earlier) | Same fix as before |
| Replies look like "[offline fake draft]" | `USE_FAKE_LLM=1` is still set | `$env:USE_FAKE_LLM="0"` and check `.env` |

---

## 10. Exercises and extensions

1. Run all four samples with the fake model, then with Gemini. What differs?
2. In `write_response`, also require review when the customer is `premium` (use `customer_history`).
3. In `classify_intent`, make **critical questions** also create a ticket (return a list in `goto`).
4. Add a `log: Annotated[list[str], operator.add]` field to the State, and let every node append its name. This is a reducer from Lesson 1.
5. Replace the fake `DOCS` dictionary in `search_documentation` with a search over real text files.
6. Add a new intent `"refund"` to `EmailClassification` and give it its own path.
7. Save the diagram: `graph.get_graph().draw_mermaid_png()` (needs internet), or paste the mermaid text from `python graph.py` into a mermaid viewer.
