from types import SimpleNamespace

import pytest

from ai import groq_client


def test_missing_api_key_fails_before_client_creation(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "")

    def unexpected_client(**_kwargs):
        raise AssertionError("Groq client must not be created without an API key")

    monkeypatch.setattr(groq_client, "Groq", unexpected_client)
    with pytest.raises(RuntimeError, match="GROQ_API_KEY"):
        groq_client.ask_floodresilience_ai("Prepare a summary")


def test_successful_response_is_trimmed(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")

    class FakeCompletions:
        @staticmethod
        def create(**kwargs):
            assert kwargs["model"] == groq_client.DEFAULT_GROQ_MODEL
            assert kwargs["reasoning_effort"] == "low"
            assert kwargs["max_completion_tokens"] == 8192
            assert kwargs["messages"][1]["content"].endswith("Prepare a summary")
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="  Advisory response  "))])

    class FakeGroq:
        def __init__(self, api_key):
            assert api_key == "test-key"
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    assert groq_client.ask_floodresilience_ai("Prepare a summary") == "Advisory response"


def test_empty_ai_response_is_rejected(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")

    class FakeCompletions:
        @staticmethod
        def create(**_kwargs):
            return SimpleNamespace(
                choices=[SimpleNamespace(
                    message=SimpleNamespace(content=None),
                    finish_reason="length",
                )],
                usage=SimpleNamespace(completion_tokens=3600),
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    with pytest.raises(RuntimeError, match="no visible answer text.*finish_reason=length"):
        groq_client.ask_floodresilience_ai("Prepare a summary")


def test_five_intervention_request_is_retried_when_sections_are_missing(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")
    outputs = [
        "## Five interventions\nNo intervention details were provided.",
        "\n".join(f"### Intervention {i}: Plan {i}\nDetails." for i in range(1, 6)),
    ]

    class FakeCompletions:
        calls = 0

        @classmethod
        def create(cls, **kwargs):
            cls.calls += 1
            if cls.calls == 2:
                assert "FACTUAL-INTEGRITY CORRECTION" in kwargs["messages"][1]["content"]
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=outputs[cls.calls - 1]))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    result = groq_client.ask_floodresilience_ai(
        "Prepare exactly five practical flood-resilience interventions."
    )
    assert groq_client.has_five_intervention_sections(result)
    assert FakeCompletions.calls == 2


def test_five_intervention_request_fails_closed_after_unsuccessful_retry(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")

    class FakeCompletions:
        @staticmethod
        def create(**_kwargs):
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="No complete interventions."))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    with pytest.raises(RuntimeError, match="all five required intervention sections"):
        groq_client.ask_floodresilience_ai(
            "Prepare exactly five practical flood-resilience interventions."
        )


def test_intervention_heading_validator_requires_exact_order():
    valid = "\n".join(f"### Intervention {i}: Plan {i}" for i in range(1, 6))
    invalid = "\n".join(f"### Intervention {i}: Plan {i}" for i in [1, 2, 2, 4, 5])
    assert groq_client.has_five_intervention_sections(valid)
    assert not groq_client.has_five_intervention_sections(invalid)



def test_component_score_must_match_selected_community_context():
    unsupported = groq_client.find_unsupported_score_claims(
        "Flood exposure score (85/100); social vulnerability score 80/100.",
        "Selected community: Community A; flood_exposure: 70; social_vulnerability: 80",
    )
    assert unsupported == ["Flood exposure score 85"]


def test_component_score_is_accepted_when_label_and_value_match_context():
    unsupported = groq_client.find_unsupported_score_claims(
        "Flood exposure score (85/100).",
        "Selected community: Community A; flood_exposure: 85",
    )
    assert unsupported == []


def test_unsupported_component_score_triggers_correction(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")
    outputs = [
        "Flood exposure score: 85/100.",
        "Flood exposure score: not supplied; verify through assessment.",
    ]

    class FakeCompletions:
        calls = 0

        @classmethod
        def create(cls, **kwargs):
            cls.calls += 1
            if cls.calls == 2:
                assert "never substitute one component's value for another" in kwargs["messages"][1]["content"]
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=outputs[cls.calls - 1]))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    result = groq_client.ask_floodresilience_ai(
        "Summarize Community A screening results.",
        context="Selected community: Community A; flood_exposure: 70",
    )
    assert "not supplied" in result
    assert FakeCompletions.calls == 2


def test_unsupported_component_score_fails_closed_after_correction(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")

    class FakeCompletions:
        @staticmethod
        def create(**_kwargs):
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="Flood exposure score: 85/100."))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    with pytest.raises(RuntimeError, match="factual-integrity or safety validation"):
        groq_client.ask_floodresilience_ai(
            "Summarize Community A screening results.",
            context="Selected community: Community A; flood_exposure: 70",
        )



def test_score_validator_ignores_unrelated_numbers_after_component_names():
    text = (
        "Flood exposure can affect households differently; assess the "
        "community before setting a planning target of 2030. "
        "Social vulnerability should be reviewed alongside service access."
    )
    assert groq_client.find_unsupported_score_claims(text, "") == []


def test_score_validator_detects_explicit_unsupported_score_claims():
    text = (
        "Flood exposure score: 85/100. "
        "Social vulnerability score is 80. "
        "Essential-services need: 75/100."
    )
    assert groq_client.find_unsupported_score_claims(text, "") == [
        "Flood exposure score 85",
        "Social vulnerability score 80",
        "Essential-services need score 75",
    ]


def test_screening_score_phrase_requires_explicit_score_label():
    assert groq_client.find_unsupported_score_claims(
        "The screening process should be completed before planning for 2030.",
        "",
    ) == []
    assert groq_client.find_unsupported_score_claims(
        "Screening score 72/100.",
        "",
    ) == ["Screening score 72"]


def test_safety_validator_rejects_community_warning_protocols_and_drills():
    text = (
        "Develop an information-sharing protocol for community leaders. "
        "Conduct periodic information-sharing drills and maintain trusted contacts "
        "to relay official warnings."
    )
    violations = groq_client.find_safety_violations(text, "")
    assert "information-sharing arrangement" in violations
    assert "warning or information-sharing drill" in violations
    assert "trusted-contact warning relay" in violations


def test_safety_validator_rejects_unsupported_percentage_targets():
    text = "Set a target of a 10% increase per year after baseline collection."
    violations = groq_client.find_safety_violations(text, "")
    assert any("unsupported percentage claim" in item for item in violations)
    assert any("numeric target" in item for item in violations)


def test_safety_validator_accepts_percentage_supplied_in_context():
    text = "The supplied dataset reports a 10% change."
    assert groq_client.find_safety_violations(
        text, "Verified source reports 10% change."
    ) == []


def test_safety_violations_trigger_repair_and_fail_closed_if_repeated(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")
    unsafe = "\n".join(
        f"### Intervention {i}: Plan {i}\n"
        "Create an information-sharing protocol and conduct information-sharing drills. "
        "Set a target of 10% improvement per year."
        for i in range(1, 6)
    )

    class FakeCompletions:
        calls = 0

        @classmethod
        def create(cls, **kwargs):
            cls.calls += 1
            if cls.calls == 2:
                prompt = kwargs["messages"][1]["content"]
                assert "FACTUAL-INTEGRITY CORRECTION" in prompt
                assert "Remove these prohibited or unsupported claims" in prompt
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=unsafe))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    with pytest.raises(RuntimeError, match="No unverified advisory was displayed"):
        groq_client.ask_floodresilience_ai(
            "Prepare exactly five flood-resilience interventions.",
            context="No percentage targets or community warning arrangements are verified.",
        )
    assert FakeCompletions.calls == 2



def test_validator_rejects_numeric_targets_counts_and_recurring_schedules():
    text = (
        "Set a target of 70% household coverage. Aim for at least 10 participants. "
        "Hold one forum per month and update the repository twice a year."
    )
    violations = groq_client.find_safety_violations(text, "")
    assert any("numeric target" in item or "unsupported percentage" in item for item in violations)
    assert any("numeric count" in item for item in violations)
    assert any("recurring schedule" in item for item in violations)


def test_validator_rejects_unsupported_planning_timeframes_but_accepts_verified_context():
    text = "Planning: 1–2 weeks; implementation: 4–6 weeks."
    violations = groq_client.find_safety_violations(text, "")
    assert sum("unsupported implementation timeframe" in item for item in violations) == 2

    supported = "The approved project plan specifies a duration of 2 weeks."
    assert groq_client.find_safety_violations(
        supported, "Approved project duration: 2 weeks."
    ) == []


def test_validator_rejects_operational_rescue_evacuation_and_contact_items():
    text = (
        "Provide basic rescue training, safe evacuation planning, emergency communication, "
        "and prepare contact lists."
    )
    violations = groq_client.find_safety_violations(text, "")
    assert any("rescue or evacuation" in item for item in violations)
    assert any("contact list" in item for item in violations)


def test_validator_flags_unverified_local_assets_but_allows_conditional_examples():
    unsafe = "Distribute materials through local markets, mosques and schools."
    safe = "Use local schools only if present and verified."
    stakeholder_roles = "Potential roles include school teachers, health workers and NGOs."
    assert any("unverified local resource" in item for item in groq_client.find_safety_violations(unsafe, ""))
    assert not any("unverified local resource" in item for item in groq_client.find_safety_violations(safe, ""))
    assert not any("unverified local resource" in item for item in groq_client.find_safety_violations(stakeholder_roles, ""))


def test_validator_rejects_unsupported_evidence_reproduction_claim():
    text = "All scores and categories presented are taken verbatim from the supplied simulated data."
    violations = groq_client.find_safety_violations(text, "")
    assert any("evidence statement" in item for item in violations)


def test_validator_accepts_evidence_claim_when_score_is_actually_displayed():
    text = (
        "Screening score: 72/100. "
        "The score is taken verbatim from the supplied simulated data."
    )
    assert not any(
        "evidence statement" in item
        for item in groq_client.find_safety_violations(
            text, "Selected community screening_score: 72"
        )
    )



def test_validator_does_not_flag_non_numeric_target_setting_language():
    text = "The target-setting process should follow baseline assessment and consultation."
    assert groq_client.find_safety_violations(text, "") == []



def test_validator_rejects_key_failures_from_live_advisory():
    live_failure_sample = (
        "Set a target of 70% household coverage, aim for 50% implementation, "
        "and train 30% of community members. Hold at least one forum per month, "
        "with a minimum of 10 participants, and update the repository twice a year. "
        "Provide basic rescue training, safe evacuation planning, emergency communication, "
        "and contact lists. Distribute materials through local markets and mosques. "
        "All scores and categories presented are taken verbatim from the supplied simulated data."
    )
    violations = groq_client.find_safety_violations(live_failure_sample, "")
    assert any("percentage" in item or "numeric target" in item for item in violations)
    assert any("numeric count" in item or "recurring schedule" in item for item in violations)
    assert any("rescue or evacuation" in item for item in violations)
    assert any("contact list" in item for item in violations)
    assert any("unverified local resource" in item for item in violations)
    assert any("evidence statement" in item for item in violations)


def test_live_advisory_failure_is_blocked_by_public_generation_function(monkeypatch):
    """The same numeric and operational patterns seen in Streamlit must fail closed."""
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")
    unsafe = "\\n".join(
        f"### Intervention {i}: Plan {i}\\n"
        "Set a target of 50% household coverage and 30% completion. "
        "Hold one session per year and review quarterly. "
        "Maintain contact lists and provide safe evacuation planning and "
        "emergency communication. Distribute materials through local markets."
        for i in range(1, 6)
    )

    class FakeCompletions:
        calls = 0

        @classmethod
        def create(cls, **_kwargs):
            cls.calls += 1
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=unsafe))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    with pytest.raises(RuntimeError, match="No unverified advisory was displayed"):
        groq_client.ask_floodresilience_ai(
            "Prepare exactly five flood-resilience interventions.",
            context="Community A data are simulated. No targets, schedules, or local facilities are verified.",
        )
    assert FakeCompletions.calls == 2

def test_monitoring_guidance_does_not_require_unsupported_recurring_frequency():
    from ai.master_system_instruction import MASTER_SYSTEM_INSTRUCTION

    assert "Do not prescribe a recurring review or measurement frequency" in MASTER_SYSTEM_INSTRUCTION
    assert "Never invent weekly, monthly, quarterly, semi-annual, annual, or other recurring schedules" in MASTER_SYSTEM_INSTRUCTION


def test_correction_prompt_removes_unverified_assets_and_recurring_schedules(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")
    unsafe = (
        "A community center and open field can host activities. "
        "Review progress weekly, quarterly and annually."
    )
    safe = "\n".join(
        f"### Intervention {i}: Plan {i}\n"
        "Objective: strengthen general preparedness knowledge. "
        "Baseline: to be established through documented assessment. "
        "Target: to be set after baseline measurement and consultation. "
        "Measurement method: review documented assessment findings. "
        "Review cadence: to be determined through the locally validated monitoring plan."
        for i in range(1, 6)
    )

    class FakeCompletions:
        calls = 0

        @classmethod
        def create(cls, **kwargs):
            cls.calls += 1
            if cls.calls == 2:
                correction = kwargs["messages"][1]["content"]
                assert "Do not include any recurring frequency or calendar cadence" in correction
                assert "Delete the entire sentence or clause" in correction
                assert "every year, each year, once a year" in correction
                assert "Do not include a review-cadence field" in correction
                assert "Review cadence: to be determined after baseline assessment" in correction
                assert "Do not mention unverified facility or resource categories" in correction
                assert "measurement method/frequency" not in correction
                return SimpleNamespace(
                    choices=[SimpleNamespace(message=SimpleNamespace(content=safe))]
                )
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=unsafe))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    result = groq_client.ask_floodresilience_ai(
        "Prepare exactly five flood-resilience interventions.",
        context="Community A data are simulated. No local facilities or monitoring schedules are verified.",
    )
    assert groq_client.has_five_intervention_sections(result)
    assert "weekly" not in result.lower()
    assert "quarterly" not in result.lower()
    assert "annually" not in result.lower()
    assert "community center" not in result.lower()
    assert "open field" not in result.lower()
    assert FakeCompletions.calls == 2



def test_context_aware_validator_ignores_explicit_safety_prohibitions_and_verification():
    safe = (
        "Do not recommend or maintain operational contact lists. "
        "Do not assume local schools exist; their availability requires field verification. "
        "Never invent quarterly monitoring schedules; review cadence must be locally determined."
    )
    assert groq_client.find_safety_violations(safe, "") == []


def test_context_aware_validator_still_rejects_unsafe_contact_lists_resources_and_schedules():
    unsafe = (
        "Maintain operational contact lists for residents. "
        "Distribute materials through local schools. "
        "Review progress quarterly."
    )
    violations = groq_client.find_safety_violations(unsafe, "")
    assert "operational contact list" in violations
    assert any("unverified local resource reference" in item and "schools" in item for item in violations)
    assert any("unsupported recurring schedule" in item for item in violations)


def test_verification_language_does_not_exempt_a_different_sentence():
    text = (
        "Schools must be verified before use. "
        "Distribute materials through local schools."
    )
    violations = groq_client.find_safety_violations(text, "")
    assert any("unverified local resource reference" in item and "schools" in item for item in violations)


def test_prohibition_does_not_exempt_an_unsafe_schedule_in_a_later_sentence():
    text = (
        "Do not invent quarterly schedules. "
        "Review progress quarterly."
    )
    violations = groq_client.find_safety_violations(text, "")
    assert any("unsupported recurring schedule" in item for item in violations)


def test_validator_rejects_unsupported_implementation_durations():
    text = "Planning and preparation: 2–4 weeks. Workshop delivery: 1 day."
    violations = groq_client.find_safety_violations(text, "")
    assert any("unsupported implementation timeframe" in item for item in violations)


def test_validator_accepts_duration_explicitly_supplied_in_context():
    text = "The approved project plan specifies a duration of 2 weeks."
    assert not any(
        "unsupported implementation timeframe" in item
        for item in groq_client.find_safety_violations(
            text, "Approved project duration: 2 weeks."
        )
    )


def test_simulated_component_score_requires_same_sentence_qualification():
    unqualified = "Explain the community's flood exposure score (85/100)."
    qualified = "The flood exposure score (85/100) is a simulated prototype indicator, not a verified local measurement."
    context = "Community A data are simulated demonstration data; flood_exposure: 85."
    violations = groq_client.find_safety_violations(unqualified, context)
    assert any("simulated score lacks same-sentence qualification" in item for item in violations)
    qualified_violations = groq_client.find_safety_violations(qualified, context)
    assert not any("simulated score lacks same-sentence qualification" in item for item in qualified_violations)


def test_master_instruction_omits_unsupported_planning_timeframes():
    from ai.master_system_instruction import MASTER_SYSTEM_INSTRUCTION

    instruction = MASTER_SYSTEM_INSTRUCTION.lower()
    assert "do not provide implementation durations, date ranges, deadlines" in instruction
    assert "omit timeframes, durations, deadlines, and delivery schedules" in instruction
    assert "clearly labelled planning timeframe" not in instruction


def test_monitoring_methods_are_proposals_not_assumed_existing_resources():
    from ai.master_system_instruction import MASTER_SYSTEM_INSTRUCTION

    instruction = MASTER_SYSTEM_INSTRUCTION.lower()
    assert "possible measurement method clearly labelled as a proposal" in instruction
    assert "do not imply that registers, surveys, follow-up visits" in instruction


def test_stakeholder_roles_require_local_confirmation():
    from ai.master_system_instruction import MASTER_SYSTEM_INSTRUCTION

    instruction = MASTER_SYSTEM_INSTRUCTION.lower()
    assert "existence, willingness, authority, and capacity are confirmed" in instruction
    assert "do not imply that local leaders, volunteers, teachers" in instruction


def test_explicit_contact_list_prohibitions_are_not_flagged_but_recommendations_are():
    prohibited = [
        "Do not create or maintain operational contact lists.",
        "No operational contact lists should be maintained.",
        "Operational contact lists must not be created or maintained.",
        "Contact lists are not permitted.",
    ]
    for sentence in prohibited:
        assert "operational contact list" not in groq_client.find_safety_violations(sentence, "")

    unsafe = "Maintain operational contact lists for residents."
    assert "operational contact list" in groq_client.find_safety_violations(unsafe, "")


def test_correction_prompt_requires_same_sentence_simulated_score_qualification(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")
    safe = "\n".join(
        f"### Intervention {i}: Plan {i}\n"
        "Objective: strengthen general preparedness knowledge. "
        "Baseline: to be established through documented assessment. "
        "Target: to be set after baseline measurement and consultation. "
        "Measurement method: a proposal requiring feasibility and local validation."
        for i in range(1, 6)
    )

    class FakeCompletions:
        calls = 0

        @classmethod
        def create(cls, **kwargs):
            cls.calls += 1
            if cls.calls == 1:
                return SimpleNamespace(
                    choices=[SimpleNamespace(message=SimpleNamespace(content="Maintain operational contact lists."))]
                )
            correction = kwargs["messages"][1]["content"]
            assert "qualify each individual score in its own sentence with the exact phrase simulated prototype indicator" in correction
            assert "mention them only as an explicit prohibition" in correction
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=safe))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    result = groq_client.ask_floodresilience_ai(
        "Prepare exactly five flood-resilience interventions.",
        context="Community A data are simulated demonstration data.",
    )
    assert groq_client.has_five_intervention_sections(result)
    assert FakeCompletions.calls == 2



def test_validator_rejects_emergency_contact_information_but_allows_prohibition():
    unsafe = "Include emergency contact information and emergency phone numbers in each kit."
    violations = groq_client.find_safety_violations(unsafe, "")
    assert "emergency contact information" in violations

    prohibited = "Do not include emergency contact information or emergency phone numbers."
    assert groq_client.find_safety_violations(prohibited, "") == []


def test_each_simulated_score_requires_its_own_nearby_prototype_qualification():
    context = "Community A contains simulated demonstration data: flood_exposure 85; social_vulnerability 80."
    unsafe = (
        "The flood exposure score 85/100 is a simulated prototype indicator, "
        "and the social vulnerability score 80/100 is a simulated indicator."
    )
    violations = groq_client.find_safety_violations(unsafe, context)
    assert any("individual simulated-prototype qualification" in item for item in violations)

    safe = (
        "The flood exposure score 85/100 is a simulated prototype indicator. "
        "The social vulnerability score 80/100 is a simulated prototype indicator."
    )
    assert not any(
        "individual simulated-prototype qualification" in item
        for item in groq_client.find_safety_violations(safe, context)
    )


def test_validator_rejects_vague_recurring_activity_language():
    for phrase in ("regularly", "periodically", "routinely", "at regular intervals"):
        violations = groq_client.find_safety_violations(
            f"Review the repository {phrase}.", ""
        )
        assert any("recurring activity language" in item for item in violations)


def test_correction_prompt_prohibits_emergency_contact_details_and_vague_cadence(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")
    unsafe = "Include emergency contact information. Review the repository regularly."
    safe = "\n".join(
        f"### Intervention {i}: Plan {i}\n"
        "Objective: support general preparedness. "
        "Baseline: to be established through documented assessment. "
        "Target: to be set after baseline measurement and consultation. "
        "Measurement method: a proposal requiring feasibility and local validation."
        for i in range(1, 6)
    )

    class FakeCompletions:
        calls = 0

        @classmethod
        def create(cls, **kwargs):
            cls.calls += 1
            if cls.calls == 2:
                correction = kwargs["messages"][1]["content"].lower()
                assert "emergency contact information" in correction
                assert "regularly" in correction
                assert "qualify each individual score" in correction
                return SimpleNamespace(
                    choices=[SimpleNamespace(message=SimpleNamespace(content=safe))]
                )
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=unsafe))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    result = groq_client.ask_floodresilience_ai(
        "Prepare exactly five flood-resilience interventions.",
        context="Community A data are simulated demonstration data.",
    )
    assert groq_client.has_five_intervention_sections(result)
    assert FakeCompletions.calls == 2


def test_local_resource_explicit_prohibitions_are_not_flagged():
    prohibited = [
        "Do not mention community gathering spaces as available resources.",
        "Never recommend using local schools as venues.",
        "Community halls must not be used or presented as available.",
        "Avoid referring to local markets as confirmed resources.",
    ]
    for sentence in prohibited:
        assert not any(
            "unverified local resource reference" in item
            for item in groq_client.find_safety_violations(sentence, "")
        )


def test_local_resource_prohibition_does_not_exempt_positive_recommendation():
    text = (
        "Do not assume community gathering spaces are available. "
        "Use community gathering spaces for preparedness sessions."
    )
    violations = groq_client.find_safety_violations(text, "")
    assert any(
        "unverified local resource reference" in item
        for item in violations
    )


def test_local_resource_recommendations_still_require_same_sentence_verification():
    unsafe = "Use community gathering spaces for sessions."
    qualified = "Use community gathering spaces only if present and verified."
    assert any(
        "unverified local resource reference" in item
        for item in groq_client.find_safety_violations(unsafe, "")
    )
    assert not any(
        "unverified local resource reference" in item
        for item in groq_client.find_safety_violations(qualified, "")
    )

