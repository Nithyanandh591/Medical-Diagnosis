"""
gui.py

Beginner-friendly Tkinter GUI for the Medical Diagnosis Expert System.

Run with:
    python gui.py
"""

import tkinter as tk
from tkinter import ttk, messagebox

from inference_engine import InferenceEngine, KnowledgeBaseError


class MedicalDiagnosisGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Medical Diagnosis Expert System")
        self.root.geometry("1100x750")
        self.root.minsize(900, 650)

        self.engine = None
        self.engine_error = None
        self.symptom_vars = {}

        self.name_var = tk.StringVar()
        self.age_var = tk.StringVar()

        try:
            self.engine = InferenceEngine("rules.json")
        except KnowledgeBaseError as error:
            self.engine_error = str(error)

        self.setup_styles()
        self.create_widgets()

        if self.engine is not None:
            self.load_symptoms()
        else:
            self.show_engine_error()

    # =========================================================
    # STYLING
    # =========================================================

    def setup_styles(self):
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Title.TLabel",
            font=("Arial", 24, "bold"),
            foreground="#17365D"
        )

        style.configure(
            "Subtitle.TLabel",
            font=("Arial", 11),
            foreground="#555555"
        )

        style.configure(
            "Diagnose.TButton",
            font=("Arial", 11, "bold"),
            padding=(15, 8)
        )

        style.configure(
            "TButton",
            font=("Arial", 10),
            padding=(12, 6)
        )

    # =========================================================
    # MAIN WIDGETS
    # =========================================================

    def create_widgets(self):

        # Header
        header = ttk.Frame(self.root, padding=(20, 15))
        header.pack(fill=tk.X)

        ttk.Label(
            header,
            text="Medical Diagnosis Expert System",
            style="Title.TLabel"
        ).pack()

        ttk.Label(
            header,
            text="Rule-Based AI • Forward Chaining",
            style="Subtitle.TLabel"
        ).pack(pady=(3, 0))

        ttk.Label(
            header,
            text=(
                "Educational use only — this system does not replace "
                "professional medical advice."
            ),
            style="Subtitle.TLabel"
        ).pack(pady=(8, 0))

        # Main frame
        main_frame = ttk.Frame(self.root, padding=(20, 5))
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Patient information
        patient_frame = ttk.LabelFrame(
            main_frame,
            text="Patient Information",
            padding=12
        )
        patient_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(
            patient_frame,
            text="Patient Name:"
        ).grid(row=0, column=0, sticky=tk.W, padx=(0, 8))

        ttk.Entry(
            patient_frame,
            textvariable=self.name_var,
            width=30
        ).grid(row=0, column=1, sticky=tk.W, padx=(0, 30))

        ttk.Label(
            patient_frame,
            text="Age:"
        ).grid(row=0, column=2, sticky=tk.W, padx=(0, 8))

        ttk.Entry(
            patient_frame,
            textvariable=self.age_var,
            width=10
        ).grid(row=0, column=3, sticky=tk.W)

        # Notebook
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.diagnosis_tab = ttk.Frame(self.notebook)
        self.reasoning_tab = ttk.Frame(self.notebook)

        self.notebook.add(
            self.diagnosis_tab,
            text="  Diagnosis  "
        )

        self.notebook.add(
            self.reasoning_tab,
            text="  AI Reasoning  "
        )

        self.create_diagnosis_tab()
        self.create_reasoning_tab()

    # =========================================================
    # DIAGNOSIS TAB
    # =========================================================

    def create_diagnosis_tab(self):

        symptoms_frame = ttk.LabelFrame(
            self.diagnosis_tab,
            text="Select Symptoms",
            padding=12
        )
        symptoms_frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=10,
            pady=(10, 5)
        )

        self.symptom_canvas = tk.Canvas(
            symptoms_frame,
            background="white",
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            symptoms_frame,
            orient=tk.VERTICAL,
            command=self.symptom_canvas.yview
        )

        self.symptom_container = ttk.Frame(
            self.symptom_canvas
        )

        self.symptom_container.bind(
            "<Configure>",
            lambda event: self.symptom_canvas.configure(
                scrollregion=self.symptom_canvas.bbox("all")
            )
        )

        self.symptom_canvas.create_window(
            (0, 0),
            window=self.symptom_container,
            anchor="nw"
        )

        self.symptom_canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.symptom_canvas.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True
        )

        scrollbar.pack(
            side=tk.RIGHT,
            fill=tk.Y
        )

        # Buttons
        button_frame = ttk.Frame(
            self.diagnosis_tab,
            padding=(10, 5)
        )
        button_frame.pack(fill=tk.X)

        self.diagnose_button = ttk.Button(
            button_frame,
            text="Diagnose",
            style="Diagnose.TButton",
            command=self.diagnose
        )
        self.diagnose_button.pack(
            side=tk.LEFT,
            padx=(0, 8)
        )

        ttk.Button(
            button_frame,
            text="Clear",
            command=self.clear_form
        ).pack(
            side=tk.LEFT,
            padx=(0, 8)
        )

        ttk.Button(
            button_frame,
            text="Exit",
            command=self.exit_application
        ).pack(side=tk.LEFT)

        # Results
        results_frame = ttk.LabelFrame(
            self.diagnosis_tab,
            text="Possible Conditions",
            padding=10
        )
        results_frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=10,
            pady=(5, 10)
        )

        self.results_text = tk.Text(
            results_frame,
            wrap=tk.WORD,
            font=("Arial", 10),
            background="#FAFAFA",
            relief=tk.FLAT,
            padx=10,
            pady=10
        )

        results_scrollbar = ttk.Scrollbar(
            results_frame,
            orient=tk.VERTICAL,
            command=self.results_text.yview
        )

        self.results_text.configure(
            yscrollcommand=results_scrollbar.set
        )

        self.results_text.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True
        )

        results_scrollbar.pack(
            side=tk.RIGHT,
            fill=tk.Y
        )

    # =========================================================
    # REASONING TAB
    # =========================================================

    def create_reasoning_tab(self):

        frame = ttk.LabelFrame(
            self.reasoning_tab,
            text="Forward Chaining Reasoning Trace",
            padding=10
        )
        frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=10,
            pady=10
        )

        self.reasoning_text = tk.Text(
            frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            background="#F7F9FC",
            relief=tk.FLAT,
            padx=10,
            pady=10
        )

        scrollbar = ttk.Scrollbar(
            frame,
            orient=tk.VERTICAL,
            command=self.reasoning_text.yview
        )

        self.reasoning_text.configure(
            yscrollcommand=scrollbar.set
        )

        self.reasoning_text.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True
        )

        scrollbar.pack(
            side=tk.RIGHT,
            fill=tk.Y
        )

    # =========================================================
    # LOAD SYMPTOMS
    # =========================================================

    def load_symptoms(self):

        for widget in self.symptom_container.winfo_children():
            widget.destroy()

        self.symptom_vars.clear()

        symptoms = sorted(
            self.engine.known_symptoms,
            key=str.lower
        )

        columns = 3

        for index, symptom in enumerate(symptoms):

            row = index // columns
            column = index % columns

            variable = tk.BooleanVar(value=False)

            self.symptom_vars[symptom] = variable

            checkbox = ttk.Checkbutton(
                self.symptom_container,
                text=symptom,
                variable=variable
            )

            checkbox.grid(
                row=row,
                column=column,
                sticky=tk.W,
                padx=20,
                pady=7
            )

        for column in range(columns):
            self.symptom_container.columnconfigure(
                column,
                weight=1
            )

    # =========================================================
    # ENGINE ERROR
    # =========================================================

    def show_engine_error(self):

        self.results_text.delete("1.0", tk.END)

        self.results_text.insert(
            tk.END,
            "Unable to load the medical knowledge base.\n\n"
            "Please make sure that:\n"
            "• rules.json exists in the project folder.\n"
            "• rules.json contains valid JSON.\n"
            "• inference_engine.py is available.\n\n"
            f"Technical information:\n{self.engine_error}"
        )

        self.diagnose_button.config(
            state=tk.DISABLED
        )

    # =========================================================
    # GET SELECTED SYMPTOMS
    # =========================================================

    def get_selected_symptoms(self):

        selected = []

        for symptom, variable in self.symptom_vars.items():
            if variable.get():
                selected.append(symptom)

        return selected

    # =========================================================
    # VALIDATE AGE
    # =========================================================

    def validate_patient_information(self):

        age_text = self.age_var.get().strip()

        # Age is optional.
        if not age_text:
            return True

        try:
            age_value = int(age_text)
        except ValueError:
            messagebox.showwarning(
                "Invalid Age",
                "Please enter a valid age."
            )
            return False

        if age_value <= 0 or age_value > 130:
            messagebox.showwarning(
                "Invalid Age",
                "Please enter an age between 1 and 130."
            )
            return False

        return True

    # =========================================================
    # DIAGNOSIS
    # =========================================================

    def diagnose(self):

        if self.engine is None:
            messagebox.showerror(
                "Knowledge Base Error",
                "The medical knowledge base could not be loaded."
            )
            return

        if not self.validate_patient_information():
            return

        selected_symptoms = self.get_selected_symptoms()

        if not selected_symptoms:
            messagebox.showwarning(
                "No Symptoms Selected",
                "Please select at least one symptom."
            )
            return

        try:

            results = self.engine.diagnose(
                selected_symptoms
            )

            self.display_results(
                results,
                selected_symptoms
            )

            self.display_reasoning()

        except Exception as error:

            messagebox.showerror(
                "Diagnosis Error",
                f"Unable to process the diagnosis.\n\n{error}"
            )

    # =========================================================
    # DISPLAY RESULTS
    # =========================================================

    def display_results(self, results, selected_symptoms):

        self.results_text.delete(
            "1.0",
            tk.END
        )

        self.results_text.insert(
            tk.END,
            "========================================\n"
            "          POSSIBLE CONDITIONS\n"
            "========================================\n\n"
        )

        patient_name = self.name_var.get().strip()
        age = self.age_var.get().strip()

        if patient_name:
            self.results_text.insert(
                tk.END,
                f"Patient: {patient_name}\n"
            )

        if age:
            self.results_text.insert(
                tk.END,
                f"Age: {age}\n"
            )

        self.results_text.insert(
            tk.END,
            "\nSelected Symptoms:\n"
        )

        for symptom in selected_symptoms:
            self.results_text.insert(
                tk.END,
                f"• {symptom}\n"
            )

        self.results_text.insert(
            tk.END,
            "\n"
        )

        if not results:

            self.results_text.insert(
                tk.END,
                "No matching condition was found based on "
                "the selected rules.\n\n"
            )

            self.results_text.insert(
                tk.END,
                "This does not mean that you do not have a "
                "medical condition.\n"
                "Please consult a qualified healthcare professional "
                "if you have concerns.\n"
            )

            return

        for index, result in enumerate(results, start=1):

            disease_name = result.get(
                "disease_name",
                "Unknown condition"
            )

            specialist = result.get(
                "specialist",
                "Not specified"
            )

            explanation = result.get(
                "explanation",
                "No explanation available."
            )

            rule_id = result.get(
                "matched_rule_id",
                "Not specified"
            )

            conditions = result.get(
                "matched_conditions",
                []
            )

            precautions = result.get(
                "precautions",
                []
            )

            note = result.get(
                "note",
                ""
            )

            self.results_text.insert(
                tk.END,
                f"{index}. {disease_name}\n"
            )

            self.results_text.insert(
                tk.END,
                f"   Rule: {rule_id}\n"
            )

            self.results_text.insert(
                tk.END,
                f"   Specialist: {specialist}\n\n"
            )

            if conditions:

                self.results_text.insert(
                    tk.END,
                    "   Matched Conditions:\n"
                )

                for condition in conditions:
                    self.results_text.insert(
                        tk.END,
                        f"   • {condition}\n"
                    )

                self.results_text.insert(
                    tk.END,
                    "\n"
                )

            self.results_text.insert(
                tk.END,
                "   Explanation:\n"
            )

            self.results_text.insert(
                tk.END,
                f"   {explanation}\n\n"
            )

            if precautions:

                self.results_text.insert(
                    tk.END,
                    "   General Precautions:\n"
                )

                for precaution in precautions:
                    self.results_text.insert(
                        tk.END,
                        f"   • {precaution}\n"
                    )

                self.results_text.insert(
                    tk.END,
                    "\n"
                )

            if note:

                self.results_text.insert(
                    tk.END,
                    f"   Note: {note}\n\n"
                )

            self.results_text.insert(
                tk.END,
                "----------------------------------------\n\n"
            )

        self.results_text.insert(
            tk.END,
            "IMPORTANT:\n"
            "This system provides possible conditions based on "
            "predefined educational rules.\n"
            "It does not replace professional medical diagnosis "
            "or medical advice.\n"
        )

    # =========================================================
    # DISPLAY REASONING
    # =========================================================

    def display_reasoning(self):

        self.reasoning_text.delete(
            "1.0",
            tk.END
        )

        trace = self.engine.get_reasoning_trace()

        self.reasoning_text.insert(
            tk.END,
            "========================================\n"
            "       FORWARD CHAINING REASONING\n"
            "========================================\n\n"
        )

        if not trace:

            self.reasoning_text.insert(
                tk.END,
                "No reasoning trace is available."
            )

            return

        for line in trace:

            self.reasoning_text.insert(
                tk.END,
                line + "\n"
            )

        self.reasoning_text.insert(
            tk.END,
            "\n----------------------------------------\n\n"
            "The above trace shows how the rule-based "
            "inference engine processed the selected facts "
            "and fired applicable rules.\n"
        )

    # =========================================================
    # CLEAR FORM
    # =========================================================

    def clear_form(self):

        self.name_var.set("")
        self.age_var.set("")

        for variable in self.symptom_vars.values():
            variable.set(False)

        self.results_text.delete(
            "1.0",
            tk.END
        )

        self.reasoning_text.delete(
            "1.0",
            tk.END
        )

        self.results_text.insert(
            tk.END,
            "Select symptoms and click Diagnose."
        )

        self.notebook.select(
            self.diagnosis_tab
        )

    # =========================================================
    # EXIT
    # =========================================================

    def exit_application(self):

        answer = messagebox.askyesno(
            "Exit",
            "Are you sure you want to exit?"
        )

        if answer:
            self.root.destroy()


# =============================================================
# MAIN
# =============================================================

def main():

    root = tk.Tk()

    MedicalDiagnosisGUI(root)

    root.mainloop()


if __name__ == "__main__":
    main()