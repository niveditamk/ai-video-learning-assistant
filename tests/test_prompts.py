from prompts import MEETINGIQ_SYSTEM_PROMPT, get_analysis_user_prompt


def test_system_prompt_rules():
    """Test that system prompt enforces critical evidence linking and anti-hallucination rules."""
    prompt = MEETINGIQ_SYSTEM_PROMPT

    # Anti-hallucination instruction check
    assert "TRUTHFULNESS & EVIDENCE LINKING" in prompt
    assert "Do NOT fabricate" in prompt

    # Decision vs suggestion distinction
    assert "CONFIRMED DECISIONS VS. SUGGESTIONS" in prompt
    assert "decision_type" in prompt

    # Missing information rule
    assert "Not specified" in prompt


def test_user_prompt_formatting():
    """Test user prompt transcript inclusion."""
    sample_transcript = "John will prepare the report."
    user_prompt = get_analysis_user_prompt(sample_transcript)

    assert sample_transcript in user_prompt
    assert "MEETING TRANSCRIPT START" in user_prompt
    assert "Not specified" in user_prompt
