import json
import os


class KnowledgeBaseError(Exception):
    """Raised when rules.json is missing, empty, malformed, or invalid."""
    pass


class InferenceEngine:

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

    def load_knowledge_base(self):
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

    @staticmethod
    def _normalize_text(text):
        """Lowercases and collapses whitespace so comparisons are consistent."""
        return " ".join(str(text).strip().lower().split())

    def normalize_symptoms(self, symptoms):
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

    def add_fact(self, fact):
        normalized_fact = self._normalize_text(fact)
        if normalized_fact and normalized_fact not in self.facts:
            self.facts.add(normalized_fact)
            return True
        return False

    def check_rule(self, rule):
        required_facts = {self._normalize_text(c) for c in rule["conditions"]}
        return required_facts.issubset(self.facts)

    def forward_chain(self):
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

    def diagnose(self, symptoms):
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

    def get_reasoning_trace(self):
        """Returns the full step-by-step reasoning trace of the last diagnose() call."""
        return self.reasoning_trace

    def get_fired_rules(self):
        """Returns the ordered list of rule IDs fired during the last diagnose() call."""
        return self.fired_rule_ids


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