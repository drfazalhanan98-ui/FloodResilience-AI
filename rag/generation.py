"""Groq-backed answer generation constrained by retrieved RAG evidence."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ai.master_system_instruction import MASTER_SYSTEM_INSTRUCTION
from config import DEFAULT_GROQ_MODEL, get_groq_api_key
from rag.grounding import GROUNDING_SYSTEM_INSTRUCTION, build_grounded_messages


@dataclass(frozen=True)
class GroundedAnswer:
    """An answer paired with the exact evidence records supplied to the model."""

    answer: str
    evidence_records: tuple[dict[str, Any], ...]
    model: str


def generate_grounded_answer(
    pipeline: Any,
    question: str,
    *,
    model: str = DEFAULT_GROQ_MODEL,
    client: Any | None = None,
    top_k: int = 5,
) -> GroundedAnswer:
    """Retrieve evidence and ask Groq to answer under explicit grounding rules.

    A client may be injected for tests. In normal application use, the Groq
    client is created from the configured API key. No evidence is not treated
    as permission to answer from memory: the grounding prompt requires the
    model to disclose that the knowledge base returned no evidence.
    """
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Enter a non-empty question.")
    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
        raise ValueError("top_k must be a positive integer.")

    evidence = pipeline.retrieve_evidence(question.strip(), top_k=top_k)
    messages = build_grounded_messages(question.strip(), evidence)
    messages[0] = {
        "role": "system",
        "content": MASTER_SYSTEM_INSTRUCTION
        + "\n\nRAG EVIDENCE GROUNDING RULES\n"
        + GROUNDING_SYSTEM_INSTRUCTION,
    }

    if client is None:
        api_key = get_groq_api_key()
        if not api_key:
            raise RuntimeError(
                "Groq API key is not configured. Add GROQ_API_KEY to Streamlit secrets."
            )
        try:
            from groq import Groq
        except ImportError as exc:
            raise RuntimeError("Install the groq package to use grounded generation.") from exc
        client = Groq(api_key=api_key)

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.2,
        max_tokens=2400,
    )
    try:
        answer = response.choices[0].message.content
    except (AttributeError, IndexError, TypeError) as exc:
        raise RuntimeError("Groq returned an unexpected response structure.") from exc
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("The AI service returned an empty response.")

    return GroundedAnswer(
        answer=answer.strip(),
        evidence_records=tuple(evidence),
        model=model,
    )
