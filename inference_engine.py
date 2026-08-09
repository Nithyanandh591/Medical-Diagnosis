"""
inference_engine.py

A generic Forward Chaining inference engine for the Medical Diagnosis
Expert System (Fundamentals of AI college project).

This module contains NO medical knowledge itself. All disease rules,
symptoms, specialists, precautions, and explanations are read from the
existing 'rules.json' knowledge base. Adding or changing a rule in
rules.json does NOT require any changes to this file.

Classical AI concepts demonstrated here:
    - Knowledge Representation (rules loaded from JSON)
    - Working Memory (facts derived during reasoning)
    - Forward Chaining (data-driven inference: facts -> rules -> new facts)
    - Explainable reasoning (a full trace of why each conclusion was reached)

No Machine Learning, Deep Learning, neural networks, or statistical
models are used anywhere in this file.

Educational disclaimer:
    This system is for educational purposes only and does not replace
    professional medical advice.
"""

import json
import os


class KnowledgeBaseError(Exception):
    """Raised when rules.json is missing, empty, malformed, or invalid."""
    pass


class InferenceEngine:
    """
    A rule-based inference engine that performs Forward Chaining over the
    rules described in rules.json.

    Reasoning cycle:
        Initial Symptoms -> Known Facts -> Check Rules ->
        Conditions Satisfied? -> Fire Rule -> Add Conclusion as New Fact ->
        Check Rules Again -> No More New Facts -> Final Diagnoses
    """

    def __init__(self, rules_file="rules.json"):
        self.rules_file = rules_file

        # Knowledge base contents (loaded once, never modified at runtime)
        self.metadata = {}
        self.known_symptoms = []   # canonical symptom names taken from rules.json
        self.rules = []            # flattened list of rule dicts (disease info attached)

        # Working memory / session state (reset on every diagnose() call)
        self.facts = set()             # normalized facts currently known to be true
        self.fired_rule_ids = []       # rule ids fired during the last session, in order
        self.reasoning_trace = []      # human-readable step-by-step trace

        self.load_knowledge_base()

    # ------------------------------------------------------------------
    # 1. Knowledge base loading
    # ------------------------------------------------------------------
    def load_knowledge_base(self):
        """
        Reads rules.json from disk, validates its structure, and flattens
        the disease -> rules hierarchy into a single list of rule records
        that are easy for the forward chaining loop to scan.
        """
        if not os.path.exists(self.rules_file):
            raise KnowledgeBaseError(
                f"Knowledge base file not found: '{self.rules_file}'"
            )

        try:
            with open(self.rules_file, "r", encoding="utf-8") as file_handle:
                data = json.load(file_handle)
        except json.JSONDecodeError as error:
            raise KnowledgeBaseError(
                f"'{self.rules_file}' contains invalid JSON: {error}"
            )

        if not data:
            raise KnowledgeBaseError(f"'{self.rules_file}' is empty.")

        diseases = data.get("diseases")
        if not diseases or not isinstance(diseases, list):
            raise KnowledgeBaseError(
                "Knowledge base is missing a valid non-empty 'diseases' list."
            )

        self.metadata = data.get("metadata", {})
        self.known_symptoms = data.get("symptoms", [])

        flattened_rules = []
        for disease in diseases:
            disease_id = disease.get("id")
            disease_name = disease.get("name")
            specialist = disease.get("specialist", "Not specified")
            precautions = disease.get("precautions", [])
            rule_list = disease.get("rules", [])

            # Skip a malformed disease entry rather than crashing the engine
            if not disease_name or not isinstance(rule_list, list):
                continue

            for rule in rule_list:
                rule_id = rule.get("id")
                conditions = rule.get("conditions")
                conclusion = rule.get("conclusion")
                explanation = rule.get("explanation", "")

                # Required fields for a valid rule: id, conditions, conclusion
                if not rule_id or not conditions or not conclusion:
                    continue

                flattened_rules.append({
                    "rule_id": rule_id,
                    "conditions": conditions,
                    "conclusion": conclusion,
                    "explanation": explanation,
                    "disease_id": disease_id,
                    "disease_name": disease_name,
                    "specialist": specialist,
                    "precautions": precautions,
                })

        if not flattened_rules:
            raise KnowledgeBaseError(
                "No valid rules were found inside the knowledge base."
            )

        self.rules = flattened_rules

    # ------------------------------------------------------------------
    # 2. Symptom / text normalization
    # ------------------------------------------------------------------
    @staticmethod
    def _normalize_text(text):
        """Lowercases and collapses whitespace so comparisons are consistent."""
        return " ".join(str(text).strip().lower().split())

    def normalize_symptoms(self, symptoms):
        """
        Converts a raw list of user-entered symptoms (which may contain
        mixed case, extra spaces, or duplicates) into a clean set of
        normalized symptom strings.

        Unknown symptoms are NOT dropped or flagged as errors - they are
        simply kept as facts that will not match any rule condition, so
        the engine never crashes on unexpected input.
        """
        if not symptoms:
            return set()

        normalized = set()
        for symptom in symptoms:
            if not isinstance(symptom, str):
                continue
            cleaned = self._normalize_text(symptom)
            if cleaned:
                normalized.add(cleaned)
        return normalized

    # ------------------------------------------------------------------
    # 3. Working memory management
    # ------------------------------------------------------------------
    def add_fact(self, fact):
        """
        Adds a single normalized fact to working memory.
        Returns True if the fact was new, False if it was already known.
        """
        normalized_fact = self._normalize_text(fact)
        if normalized_fact and normalized_fact not in self.facts:
            self.facts.add(normalized_fact)
            return True
        return False

    # ------------------------------------------------------------------
    # 4. Rule checking
    # ------------------------------------------------------------------
    def check_rule(self, rule):
        """
        A rule fires only when ALL of its listed conditions are present in
        the current set of known facts (simple AND-matching, as required
        for an explainable, deterministic IF-THEN rule system).
        """
        required_facts = {self._normalize_text(c) for c in rule["conditions"]}
        return required_facts.issubset(self.facts)

    # ------------------------------------------------------------------
    # 5. Forward chaining
    # ------------------------------------------------------------------
    def forward_chain(self):
        """
        Repeatedly scans every rule in the knowledge base and fires any
        rule whose conditions are fully satisfied by the current facts.
        Each fired rule's conclusion is added as a new fact. The engine
        keeps re-scanning until a full pass produces no new facts
        (i.e. a fixed point is reached) - this is what makes it genuine
        Forward Chaining rather than a single lookup pass.

        Returns the list of rule records that fired, in firing order.
        """
        self.fired_rule_ids = []
        matched_rules = []

        new_fact_derived = True
        while new_fact_derived:
            new_fact_derived = False

            for rule in self.rules:
                if rule["rule_id"] in self.fired_rule_ids:
                    continue  # a rule fires at most once per reasoning session

                if self.check_rule(rule):
                    self.fired_rule_ids.append(rule["rule_id"])
                    matched_rules.append(rule)

                    self.reasoning_trace.append(
                        f"Rule {rule['rule_id']} fired: "
                        f"{' + '.join(rule['conditions'])} -> {rule['conclusion']}"
                    )

                    added_new_fact = self.add_fact(rule["conclusion"])
                    if added_new_fact:
                        self.reasoning_trace.append(
                            f"New fact added: {rule['conclusion']}"
                        )
                        # A new fact might satisfy other, not-yet-checked
                        # rules, so keep looping until nothing changes.
                        new_fact_derived = True

        return matched_rules

    # ------------------------------------------------------------------
    # 6. Public diagnose() entry point
    # ------------------------------------------------------------------
    def diagnose(self, symptoms):
        """
        Main entry point for the expert system.

        Args:
            symptoms: a list of raw symptom strings selected/typed by the user.

        Returns:
            A list of dictionaries (one per unique diagnosed condition),
            each structured for easy use by a future GUI:
                {
                    "disease_id": ...,
                    "disease_name": ...,
                    "matched_rule_id": ...,
                    "matched_conditions": [...],
                    "explanation": ...,
                    "specialist": ...,
                    "precautions": [...],
                    "note": "Possible condition based on the selected rules. ..."
                }
        """
        # Reset working memory for a fresh, independent reasoning session
        self.facts = set()
        self.fired_rule_ids = []
        self.reasoning_trace = []

        normalized_symptoms = self.normalize_symptoms(symptoms)

        if not normalized_symptoms:
            self.reasoning_trace.append(
                "No symptoms were provided. No diagnosis is possible."
            )
            return []

        # Step 1: seed working memory with the user's symptoms as initial facts
        self.reasoning_trace.append("Initial facts (from user symptoms):")
        for symptom in sorted(normalized_symptoms):
            self.add_fact(symptom)
            self.reasoning_trace.append(f"- {symptom.title()}")

        # Step 2: run forward chaining until no new facts can be derived
        matched_rules = self.forward_chain()

        # Step 3: build de-duplicated, structured results (one per disease)
        results = []
        seen_diseases = set()

        for rule in matched_rules:
            disease_name = rule["disease_name"]
            if disease_name in seen_diseases:
                continue
            seen_diseases.add(disease_name)

            results.append({
                "disease_id": rule["disease_id"],
                "disease_name": disease_name,
                "matched_rule_id": rule["rule_id"],
                "matched_conditions": rule["conditions"],
                "explanation": rule["explanation"],
                "specialist": rule["specialist"],
                "precautions": rule["precautions"],
                "note": (
                    "Possible condition based on the selected rules. "
                    "This system is for educational purposes and does not "
                    "replace professional medical advice."
                ),
            })

        if results:
            diagnosis_names = ", ".join(r["disease_name"] for r in results)
            self.reasoning_trace.append(f"Final conclusion(s): {diagnosis_names}")
        else:
            self.reasoning_trace.append(
                "No rule conditions were fully satisfied. No diagnosis could be derived."
            )

        return results

    # ------------------------------------------------------------------
    # 7. Trace / fired-rule accessors (for a future gui.py)
    # ------------------------------------------------------------------
    def get_reasoning_trace(self):
        """Returns the full step-by-step reasoning trace of the last diagnose() call."""
        return self.reasoning_trace

    def get_fired_rules(self):
        """Returns the ordered list of rule IDs fired during the last diagnose() call."""
        return self.fired_rule_ids


# ----------------------------------------------------------------------
# Demonstration only - run this file directly to see the engine in action.
# No GUI code here; this is purely for quick manual verification.
# ----------------------------------------------------------------------
if __name__ == "__main__":
    engine = InferenceEngine("rules.json")

    print("=== Medical Diagnosis Expert System - Forward Chaining Demo ===\n")

    sample_symptoms = ["fever", " Cough ", "BODY PAIN", "fatigue"]
    print(f"Input symptoms: {sample_symptoms}\n")

    diagnoses = engine.diagnose(sample_symptoms)

    print("--- Reasoning Trace ---")
    for line in engine.get_reasoning_trace():
        print(line)

    print("\n--- Fired Rules ---")
    print(engine.get_fired_rules())

    print("\n--- Diagnosis Results ---")
    if not diagnoses:
        print("No condition matched the given symptoms.")
    for result in diagnoses:
        print(f"\nCondition: {result['disease_name']}")
        print(f"Matched Rule: {result['matched_rule_id']}")
        print(f"Matched Conditions: {result['matched_conditions']}")
        print(f"Explanation: {result['explanation']}")
        print(f"Suggested Specialist: {result['specialist']}")
        print(f"Precautions: {result['precautions']}")
        print(f"Note: {result['note']}")