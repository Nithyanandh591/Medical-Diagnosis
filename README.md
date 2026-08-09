# Medical Diagnosis Expert System

A simple **Rule-Based Artificial Intelligence Expert System** that suggests possible medical conditions based on selected symptoms.

The project uses **Forward Chaining** for reasoning and does **not use Machine Learning**.

> **Note:** This project is for educational purposes only and is not a replacement for professional medical advice.

---

## 1. Features

* Select symptoms using a graphical interface.
* Identify possible medical conditions using predefined rules.
* Uses Forward Chaining for inference.
* Displays the reasoning process.
* Handles multiple possible conditions.
* Uses a JSON file as the knowledge base.
* Includes basic test cases for the inference engine.

---

## 2. Technologies Used

* **Python 3**
* **Tkinter** – GUI
* **JSON** – Knowledge Base
* **Forward Chaining** – AI algorithm

No Machine Learning libraries are used.

---

## 3. Project Structure

```text
MedicalDiagnosis/
│
├── app.py
├── gui.py
├── inference_engine.py
├── rules.json
├── test_engine.py
└── README.md
```

### Files

**`app.py`**
Main entry point of the application.

**`gui.py`**
Contains the graphical user interface.

**`inference_engine.py`**
Contains the Forward Chaining inference engine.

**`rules.json`**
Contains the symptoms, rules, diseases, and other knowledge used by the system.

**`test_engine.py`**
Contains test cases for the inference engine.

---

## 4. How It Works

The system follows this process:

```text
User selects symptoms
        ↓
Symptoms become facts
        ↓
Inference Engine checks rules
        ↓
Matching rules are fired
        ↓
Possible conditions are generated
        ↓
Results and reasoning are displayed
```

For example:

```text
IF Fever AND Cough AND Body Pain AND Fatigue
THEN Influenza
```

If the user selects all four symptoms, the rule can fire and **Influenza** can be suggested.

---

## 5. Forward Chaining

Forward Chaining is a **data-driven reasoning method**.

The system starts with the symptoms provided by the user and checks the rules one by one.

If all conditions of a rule are satisfied, its conclusion is added.

Example:

```text
Facts:
Fever
Cough
Body Pain
Fatigue

Rule:
Fever + Cough + Body Pain + Fatigue
                ↓
            Influenza
```

The process continues until no more rules can be fired.

---

## 6. Running the Project

Make sure Python 3 is installed.

Check using:

```bash
python --version
```

Run the application:

```bash
python app.py
```

The Medical Diagnosis GUI will open.

---

## 7. Running Tests

To test the inference engine, run:

```bash
python test_engine.py
```

The test program will display `PASS` or `FAIL` for each test.

---

## 8. AI Used in the Project

This project uses:

* Rule-Based AI
* Knowledge Representation
* Forward Chaining
* Expert System

It does **not** use:

* Machine Learning
* Deep Learning
* Neural Networks
* Model Training

---

## 9. Limitations

* The system can only use the rules provided in `rules.json`.
* It cannot learn new medical knowledge automatically.
* Its results depend on the rules in the knowledge base.
* It is not intended for real medical diagnosis.

---

## 10. Disclaimer

This application is developed as a college Artificial Intelligence project for educational purposes.

It should not be used as a substitute for a qualified medical professional.
