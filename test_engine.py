"""
test_engine.py

Simple, beginner-friendly test cases for inference_engine.py.

No testing frameworks required - just plain Python assertions with
clear PASS/FAIL messages, so it is easy to read for a college AI project.

Run with:
    python test_engine.py
"""

from inference_engine import InferenceEngine, KnowledgeBaseError


def run_test(description, test_function):
    """Run one test and print a clear PASS/FAIL message."""
    try:
        test_function()
        print(f"[PASS] {description}")
    except AssertionError as error:
        print(f"[FAIL] {description} -> {error}")
    except Exception as error:
        print(f"[ERROR] {description} -> {type(error).__name__}: {error}")


def test_exact_match_influenza(engine):
    """Test that the exact Influenza rule fires."""
    results = engine.diagnose(
        ["Fever", "Cough", "Body Pain", "Fatigue"]
    )

    disease_names = [r["disease_name"] for r in results]

    assert "Influenza" in disease_names, (
        f"Expected Influenza, got {disease_names}"
    )


def test_case_insensitive_and_whitespace(engine):
    """Test case-insensitive and whitespace-tolerant symptom input."""
    results = engine.diagnose(
        [" fever ", "COUGH", "Body pain", "  fatigue"]
    )

    disease_names = [r["disease_name"] for r in results]

    assert "Influenza" in disease_names, (
        f"Expected Influenza, got {disease_names}"
    )


def test_duplicate_symptoms_are_ignored(engine):
    """Test that duplicate symptoms are treated as one fact."""
    results = engine.diagnose(
        ["Fever", "fever", "FEVER", "Chills", "Weakness"]
    )

    disease_names = [r["disease_name"] for r in results]

    assert "Viral Fever" in disease_names, (
        f"Expected Viral Fever, got {disease_names}"
    )


def test_multiple_diseases_can_fire(engine):
    """
    Test that multiple matching rules can fire for the same input.

    These symptoms can match more than one disease according to
    the existing knowledge base.
    """
    symptoms = [
        "Breathlessness",
        "Wheezing",
        "Chest Discomfort",
        "Severe Headache",
        "Vomiting"
    ]

    results = engine.diagnose(symptoms)

    disease_names = {r["disease_name"] for r in results}

    assert "Asthma" in disease_names, (
        f"Expected Asthma in {disease_names}"
    )

    assert "Migraine" in disease_names, (
        f"Expected Migraine in {disease_names}"
    )


def test_no_symptoms_returns_empty(engine):
    """Test that empty input produces no diagnosis."""
    results = engine.diagnose([])

    assert results == [], (
        f"Expected no results for empty input, got {results}"
    )


def test_unknown_symptoms_do_not_crash(engine):
    """Test that unknown symptoms are handled safely."""
    results = engine.diagnose(
        ["Purple Sneezes", "Alien Fever"]
    )

    assert results == [], (
        f"Expected no results for unknown symptoms, got {results}"
    )


def test_partial_symptoms_do_not_fire_rule(engine):
    """
    Test that an incomplete set of symptoms does not fire
    a rule that requires additional symptoms.

    Influenza requires:
        Fever + Cough + Body Pain + Fatigue

    Only two symptoms are provided here.
    """
    results = engine.diagnose(["Fever", "Cough"])

    disease_names = [r["disease_name"] for r in results]

    assert "Influenza" not in disease_names, (
        f"Influenza should not fire with incomplete symptoms, "
        f"got {disease_names}"
    )


def test_reasoning_trace_is_populated(engine):
    """Test that the reasoning trace is generated."""
    engine.diagnose(
        ["Fever", "Cough", "Body Pain", "Fatigue"]
    )

    trace = engine.get_reasoning_trace()

    assert len(trace) > 0, (
        "Reasoning trace should not be empty after a diagnosis"
    )

    assert any("Influenza" in line for line in trace), (
        "Reasoning trace should mention Influenza"
    )


def test_fired_rules_are_tracked(engine):
    """Test that the correct rule ID is recorded."""
    engine.diagnose(
        ["Fever", "Cough", "Body Pain", "Fatigue"]
    )

    fired = engine.get_fired_rules()

    assert "R003" in fired, (
        f"Expected R003 to fire, fired rules were {fired}"
    )


def test_missing_rules_file_raises_error():
    """Test that a missing knowledge-base file raises an error."""
    try:
        InferenceEngine("this_file_does_not_exist.json")

        raise AssertionError(
            "Expected KnowledgeBaseError was not raised"
        )

    except KnowledgeBaseError:
        # This is the expected result.
        pass


def main():
    """Run the complete test suite."""

    engine = InferenceEngine("rules.json")

    print("=== Running Inference Engine Test Suite ===\n")

    run_test(
        "Exact symptom match fires Influenza",
        lambda: test_exact_match_influenza(engine)
    )

    run_test(
        "Case-insensitive / whitespace-tolerant input",
        lambda: test_case_insensitive_and_whitespace(engine)
    )

    run_test(
        "Duplicate symptoms are treated as one fact",
        lambda: test_duplicate_symptoms_are_ignored(engine)
    )

    run_test(
        "Multiple unrelated diseases can fire in one session",
        lambda: test_multiple_diseases_can_fire(engine)
    )

    run_test(
        "Empty symptom list returns no diagnosis",
        lambda: test_no_symptoms_returns_empty(engine)
    )

    run_test(
        "Unknown symptoms are handled gracefully",
        lambda: test_unknown_symptoms_do_not_crash(engine)
    )

    run_test(
        "Incomplete symptom set does not fire a rule",
        lambda: test_partial_symptoms_do_not_fire_rule(engine)
    )

    run_test(
        "Reasoning trace is generated correctly",
        lambda: test_reasoning_trace_is_populated(engine)
    )

    run_test(
        "Fired rule IDs are tracked correctly",
        lambda: test_fired_rules_are_tracked(engine)
    )

    run_test(
        "Missing rules.json raises KnowledgeBaseError",
        test_missing_rules_file_raises_error
    )

    print("\n=== Test Suite Complete ===")

    # ---------------------------------------------------------
    # Example usage for future gui.py
    # ---------------------------------------------------------

    print("\n=== Example Usage ===")

    symptoms = ["Fever", "Cough", "Body Pain"]

    results = engine.diagnose(symptoms)

    print("\nInput Symptoms:")
    for symptom in symptoms:
        print(f"- {symptom}")

    print("\nPossible Diagnoses:")

    if results:
        for result in results:
            print(f"- {result['disease_name']}")
    else:
        print("- No matching condition found.")

    print("\nReasoning Trace:")

    for line in engine.get_reasoning_trace():
        print(line)


if __name__ == "__main__":
    main()