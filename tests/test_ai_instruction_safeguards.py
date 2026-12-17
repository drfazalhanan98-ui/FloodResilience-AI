from ai.master_system_instruction import MASTER_INSTRUCTION_VERSION, MASTER_SYSTEM_INSTRUCTION


def test_master_instruction_version_is_updated():
    assert MASTER_INSTRUCTION_VERSION == "2.4"


def test_numeric_claims_require_traceable_evidence():
    instruction = MASTER_SYSTEM_INSTRUCTION.lower()
    assert "every numerical factual claim must be traceable" in instruction
    assert "never invent a numeric baseline, target, benchmark, threshold" in instruction
    assert "to be established through a documented field assessment" in instruction


def test_warning_thresholds_and_shelter_ratios_are_not_invented():
    instruction = MASTER_SYSTEM_INSTRUCTION.lower()
    assert "never propose a numeric river-height, rainfall, flow, or sensor threshold" in instruction
    assert "do not invent shelter-per-population ratios" in instruction


def test_final_numerical_audit_is_required():
    instruction = MASTER_SYSTEM_INSTRUCTION.lower()
    assert "before finalizing, audit every number in the response" in instruction
    assert "remove unsupported numbers" in instruction



def test_simulated_scores_are_individually_qualified_and_contact_details_excluded():
    instruction = MASTER_SYSTEM_INSTRUCTION.lower()
    assert "qualify each individual score in its own sentence" in instruction
    assert "simulated prototype indicator" in instruction
    assert "do not recommend, compile, distribute, store, or request emergency contact information" in instruction
    assert "regularly" in instruction and "periodically" in instruction
