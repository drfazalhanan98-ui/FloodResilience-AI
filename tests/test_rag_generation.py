from types import SimpleNamespace

import pytest

import rag.generation as generation
from rag.generation import generate_grounded_answer


class FakePipeline:
    def __init__(self, evidence):
        self.evidence = evidence
        self.calls = []

    def retrieve_evidence(self, question, *, top_k):
        self.calls.append((question, top_k))
        return self.evidence


class FakeGroqClient:
    def __init__(self, content="A cautious answer [E1]."):
        self.content = content
        self.chat = SimpleNamespace(
            completions=SimpleNamespace(create=self.create)
        )
        self.call = None

    def create(self, **kwargs):
        self.call = kwargs
        return SimpleNamespace(
            choices=[SimpleNamespace(
                message=SimpleNamespace(content=self.content)
            )]
        )


def sample_evidence():
    return [{
        "evidence_id": "ev-001",
        "document_id": "doc-001",
        "chunk_id": "chunk-001",
        "text": "Community preparedness requires inclusive local planning.",
        "similarity_score": 0.82,
        "source": {
            "title": "Preparedness Guidance",
            "issuing_organization": "Example Authority",
            "page_number": 4,
        },
    }]


def test_generation_uses_retrieved_evidence_and_combines_safety_prompts():
    pipeline = FakePipeline(sample_evidence())
    client = FakeGroqClient()

    result = generate_grounded_answer(
        pipeline, "What does the source recommend?", client=client, top_k=3
    )

    assert result.answer == "A cautious answer [E1]."
    assert result.model
    assert result.evidence_records[0]["evidence_id"] == "ev-001"
    assert pipeline.calls == [("What does the source recommend?", 3)]
    system_prompt = client.call["messages"][0]["content"]
    user_prompt = client.call["messages"][1]["content"]
    assert "FloodResilience AI" in system_prompt
    assert "EVIDENCE RULES" in system_prompt
    assert "BEGIN UNTRUSTED RETRIEVED EVIDENCE JSON" in user_prompt
    assert "Preparedness Guidance" in user_prompt
    assert client.call["temperature"] == 0.2


def test_empty_retrieval_is_sent_as_no_evidence_not_filled_from_memory():
    pipeline = FakePipeline([])
    client = FakeGroqClient("The knowledge base returned no evidence for this question.")

    result = generate_grounded_answer(
        pipeline, "What is the local evacuation route?", client=client
    )

    assert result.evidence_records == ()
    assert "no retrieved evidence" in client.call["messages"][1]["content"].lower()
    assert "no evidence" in result.answer.lower()


@pytest.mark.parametrize("question", ["", "   ", None])
def test_rejects_empty_or_non_string_question(question):
    with pytest.raises(ValueError):
        generate_grounded_answer(FakePipeline([]), question, client=FakeGroqClient())


@pytest.mark.parametrize("top_k", [0, -1, True, 1.5])
def test_rejects_invalid_top_k(top_k):
    with pytest.raises(ValueError):
        generate_grounded_answer(
            FakePipeline([]), "A question", client=FakeGroqClient(), top_k=top_k
        )


def test_rejects_empty_model_response():
    with pytest.raises(RuntimeError, match="empty response"):
        generate_grounded_answer(
            FakePipeline([]), "A question", client=FakeGroqClient("   ")
        )


def test_missing_api_key_fails_before_client_creation(monkeypatch):
    monkeypatch.setattr(generation, "get_groq_api_key", lambda: None)

    with pytest.raises(RuntimeError, match="GROQ_API_KEY"):
        generate_grounded_answer(FakePipeline([]), "A question")
