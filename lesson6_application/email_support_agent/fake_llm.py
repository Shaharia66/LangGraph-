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
