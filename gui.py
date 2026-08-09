"""
gui.py

Tkinter front-end for the Medical Diagnosis Expert System.

This file contains NO diagnosis logic, NO hardcoded diseases, and NO
hardcoded symptom list. All reasoning is delegated to the existing
InferenceEngine (inference_engine.py), which performs Forward Chaining
over the existing rules.json knowledge base.

Architecture:

    GUI  --selected symptoms-->  InferenceEngine.diagnose()
                                        |
                                  Forward Chaining
                                        |
                                    rules.json
                                        |
    GUI  <--structured results--  InferenceEngine

Classical AI project - no Machine Learning, Deep Learning, or neural
networks are used anywhere in this application.

Run with:
    python app.py
"""

import tkinter as tk
from tkinter import ttk, messagebox

from inference_engine import InferenceEngine, KnowledgeBaseError


# Educational disclaimer text, reused in a couple of places in the UI
DISCLAIMER_TEXT = (
    "Educational use only \u2014 this system does not replace professional "
    "medical advice."
)

FULL_DISCLAIMER_TEXT = (
    "Educational purposes only.\n"
    "This system provides rule-based possible conditions and does not "
    "replace professional medical diagnosis or medical advice."
)

NOT_SPECIFIED = "Not specified"


class MedicalDiagnosisGUI:
    """
    The main application window.

    Responsible only for:
        - Building the interface
        - Collecting patient info and selected symptoms
        - Calling InferenceEngine.diagnose()
        - Displaying results and the reasoning trace

    All actual reasoning happens inside InferenceEngine.
    """

    def __init__(self, root):
        self.root = root
        self.root.title("Medical Diagnosis Expert System")
        self.root.geometry("1100x800")
        self.root.minsize(950, 700)
        self.root.configure(bg="#f4f6f8")

        # tk.BooleanVar for every symptom checkbox, keyed by the exact
        # symptom text as it appears in rules.json
        self.symptom_vars = {}

        # Try to load the inference engine (and therefore rules.json) once,
        # up front, so a broken knowledge base is reported immediately
        # instead of failing later when the user clicks "Diagnose".
        self.engine = None
        self.engine_error = None
        try:
            self.engine = InferenceEngine("rules.json")
        except KnowledgeBaseError as error:
            # Keep the technical detail for developers, but the GUI will
            # only ever show a friendly message to the user.
            self.engine_error = str(error)

        self._configure_styles()
        self.create_widgets()

        if self.engine is None:
            # The window still opens so the user isn't left with nothing,
            # but diagnosis is disabled and a clear error is shown.
            self._show_engine_load_error()

    # ------------------------------------------------------------------
    # Styling
    # ------------------------------------------------------------------
    def _configure_styles(self):
        """Sets up a simple, consistent color scheme and fonts via ttk styles."""
        style = ttk.Style()
        # "clam" renders consistently across platforms and allows custom colors
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass  # fall back to whatever default theme is available

        bg_color = "#f4f6f8"
        accent_color = "#2f5d8a"

        style.configure("TFrame", background=bg_color)
        style.configure("TLabel", background=bg_color, font=("Segoe UI", 10))
        style.configure("Header.TLabel", background=accent_color,
                         foreground="white", font=("Segoe UI", 18, "bold"))
        style.configure("SubHeader.TLabel", background=accent_color,
                         foreground="#dce8f5", font=("Segoe UI", 10))
        style.configure("Disclaimer.TLabel", background=bg_color,
                         foreground="#8a1f1f", font=("Segoe UI", 9, "italic"))
        style.configure("SectionTitle.TLabel", background=bg_color,
                         foreground="#2f5d8a", font=("Segoe UI", 12, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("Diagnose.TButton", font=("Segoe UI", 10, "bold"))
        style.configure("TCheckbutton", background="white", font=("Segoe UI", 10))
        style.configure("TNotebook", background=bg_color)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=(14, 7))

    # ------------------------------------------------------------------
    # Widget construction
    # ------------------------------------------------------------------
    def create_widgets(self):
        """
        Builds the entire interface.

        Layout is a single main Notebook with two tabs:
            - "Diagnosis": patient info, compact symptom selection,
              action buttons, and a large, informative Possible
              Conditions results area (all stacked vertically).
            - "AI Reasoning": the raw Forward Chaining trace from the
              inference engine.
        """
        self._create_header()

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        diagnosis_tab = ttk.Frame(notebook)
        reasoning_tab = ttk.Frame(notebook)
        notebook.add(diagnosis_tab, text="Diagnosis")
        notebook.add(reasoning_tab, text="AI Reasoning")

        self._create_diagnosis_tab(diagnosis_tab)
        self._create_reasoning_tab(reasoning_tab)

    def _create_header(self):
        """Top banner with the title, subtitle, and disclaimer."""
        header = tk.Frame(self.root, bg="#2f5d8a")
        header.pack(fill=tk.X)

        ttk.Label(header, text="Medical Diagnosis Expert System",
                  style="Header.TLabel").pack(pady=(14, 0), padx=16, anchor="w")
        ttk.Label(header, text="Rule-Based AI \u2022 Forward Chaining",
                  style="SubHeader.TLabel").pack(pady=(0, 12), padx=16, anchor="w")

        ttk.Label(self.root, text=DISCLAIMER_TEXT,
                  style="Disclaimer.TLabel").pack(pady=(6, 0), padx=16, anchor="w")

    # ------------------------------------------------------------------
    # Diagnosis tab (patient info -> symptoms -> buttons -> results)
    # ------------------------------------------------------------------
    def _create_diagnosis_tab(self, parent):
        """
        Builds the Diagnosis tab as a single vertical stack:

            Patient Information
            Select Symptoms        (compact, ~200px, scrollable)
            [ Diagnose ] [ Clear ] [ Exit ]
            Possible Conditions    (large, most of the remaining space)
        """
        container = ttk.Frame(parent)
        container.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        self._create_patient_section(container)
        self._create_symptom_section(container)
        self._create_button_section(container)
        self._create_results_section(container)

    def _create_patient_section(self, parent):
        """Patient Name / Age fields - display only, never used in reasoning."""
        section = ttk.Frame(parent)
        section.pack(fill=tk.X, pady=(4, 8))

        ttk.Label(section, text="Patient Information",
                  style="SectionTitle.TLabel").grid(row=0, column=0, columnspan=4,
                                                      sticky="w", pady=(0, 6))

        ttk.Label(section, text="Patient Name:").grid(row=1, column=0, sticky="w", pady=4)
        self.name_entry = ttk.Entry(section, width=28)
        self.name_entry.grid(row=1, column=1, sticky="w", pady=4, padx=(8, 24))

        ttk.Label(section, text="Age:").grid(row=1, column=2, sticky="w", pady=4)
        self.age_entry = ttk.Entry(section, width=8)
        self.age_entry.grid(row=1, column=3, sticky="w", pady=4, padx=(8, 0))

    def _create_symptom_section(self, parent):
        """
        Compact, scrollable, multi-column checkbox list of symptoms.

        The symptom list is NOT hardcoded here - it is read from
        self.engine.known_symptoms, which InferenceEngine populated
        directly from the "symptoms" list inside rules.json. Adding a
        new symptom to rules.json will automatically make it appear here
        the next time the application is started.

        This area is intentionally kept short (~200px) so the "Possible
        Conditions" results area below gets most of the screen space.
        """
        section = ttk.Frame(parent)
        section.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(section, text="Select Symptoms",
                  style="SectionTitle.TLabel").pack(anchor="w")
        ttk.Label(section, text="Check all symptoms that apply:").pack(anchor="w", pady=(0, 4))

        # A fixed-height Canvas + Scrollbar keeps this section compact
        # regardless of how many symptoms rules.json defines.
        canvas_frame = tk.Frame(section, height=200)
        canvas_frame.pack(fill=tk.X)
        canvas_frame.pack_propagate(False)  # enforce the fixed height

        canvas = tk.Canvas(canvas_frame, bg="white", highlightthickness=1,
                            highlightbackground="#cccccc")
        scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=canvas.yview)
        self.symptom_container = tk.Frame(canvas, bg="white")

        self.symptom_container.bind(
            "<Configure>",
            lambda event: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.symptom_container, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Let the mouse wheel scroll the canvas when hovering over it
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"))

        self.load_symptoms()
        self.create_symptom_checkboxes()

    def _create_button_section(self, parent):
        """Diagnose / Clear / Exit action buttons."""
        section = ttk.Frame(parent)
        section.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(section, text="Diagnose", style="Diagnose.TButton",
                   command=self.diagnose).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(section, text="Clear",
                   command=self.clear_form).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(section, text="Exit",
                   command=self.exit_application).pack(side=tk.LEFT)

    def _create_results_section(self, parent):
        """
        The main focus of the Diagnosis tab: a large, scrollable,
        color-tagged text area titled "Possible Conditions" that takes
        up most of the remaining vertical space.
        """
        section = ttk.Frame(parent)
        section.pack(fill=tk.BOTH, expand=True)

        ttk.Label(section, text="Possible Conditions",
                  style="SectionTitle.TLabel").pack(anchor="w", pady=(0, 6))

        text_frame = ttk.Frame(section)
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.results_text = tk.Text(text_frame, wrap=tk.WORD, font=("Segoe UI", 10),
                                     bg="white", relief=tk.FLAT, padx=12, pady=10)
        results_scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL,
                                           command=self.results_text.yview)
        self.results_text.configure(yscrollcommand=results_scrollbar.set)

        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        results_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self._configure_result_tags()
        self.results_text.configure(state=tk.DISABLED)  # read-only by default

        # Footer disclaimer, always visible under the results panel
        footer = tk.Label(section, text=FULL_DISCLAIMER_TEXT, bg="#f4f6f8",
                           fg="#8a1f1f", font=("Segoe UI", 8, "italic"),
                           justify=tk.LEFT, wraplength=1000)
        footer.pack(fill=tk.X, pady=(6, 0), anchor="w")

        self._reset_results_text()

    def _configure_result_tags(self):
        """
        Defines the text styling tags used to format the Possible
        Conditions area: bold headings, colored condition names,
        subheadings, bullet points, and separator lines.
        """
        self.results_text.tag_configure(
            "summary_title", font=("Segoe UI", 12, "bold"), foreground="#2f5d8a",
            spacing3=6
        )
        self.results_text.tag_configure(
            "label", font=("Segoe UI", 10, "bold"), foreground="#333333"
        )
        self.results_text.tag_configure(
            "condition_heading", font=("Segoe UI", 12, "bold"), foreground="#1b5e20",
            spacing1=10, spacing3=4
        )
        self.results_text.tag_configure(
            "subheading", font=("Segoe UI", 10, "bold"), foreground="#2f5d8a",
            spacing1=6
        )
        self.results_text.tag_configure(
            "bullet", font=("Segoe UI", 10), lmargin1=18, lmargin2=18
        )
        self.results_text.tag_configure(
            "normal", font=("Segoe UI", 10), lmargin1=4, lmargin2=4
        )
        self.results_text.tag_configure(
            "separator", font=("Consolas", 10), foreground="#999999"
        )
        self.results_text.tag_configure(
            "count_banner", font=("Segoe UI", 11, "bold"), foreground="white",
            background="#2f5d8a", spacing1=8, spacing3=8
        )
        self.results_text.tag_configure(
            "no_match_banner", font=("Segoe UI", 11, "bold"), foreground="white",
            background="#8a1f1f", spacing1=8, spacing3=8
        )
        self.results_text.tag_configure(
            "note", font=("Segoe UI", 9, "italic"), foreground="#8a1f1f",
            lmargin1=4, lmargin2=4, spacing1=4
        )

    # ------------------------------------------------------------------
    # AI Reasoning tab
    # ------------------------------------------------------------------
    def _create_reasoning_tab(self, parent):
        """
        Displays the raw, unmodified reasoning trace produced by
        engine.get_reasoning_trace(). This tab is kept separate from the
        diagnosis results and never fabricates or edits the trace.
        """
        container = ttk.Frame(parent)
        container.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        ttk.Label(container, text="AI Reasoning (Forward Chaining Trace)",
                  style="SectionTitle.TLabel").pack(anchor="w", pady=(4, 6))

        self.reasoning_text = self._create_scrollable_text(container)

    @staticmethod
    def _create_scrollable_text(parent):
        """Creates a read-only, scrollable Text widget inside the given parent."""
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        text_widget = tk.Text(frame, wrap=tk.WORD, font=("Consolas", 10),
                               bg="white", relief=tk.FLAT, padx=10, pady=10)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)

        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        text_widget.configure(state=tk.DISABLED)  # read-only by default
        return text_widget

    # ------------------------------------------------------------------
    # Symptom loading (dynamic - reads from the InferenceEngine)
    # ------------------------------------------------------------------
    def load_symptoms(self):
        """
        Retrieves the list of known symptoms from the already-loaded
        InferenceEngine. This list originates entirely from rules.json
        (engine.known_symptoms), so no symptom names are hardcoded here.
        """
        if self.engine is not None:
            self.available_symptoms = list(self.engine.known_symptoms)
        else:
            self.available_symptoms = []

    def create_symptom_checkboxes(self):
        """Lays out one checkbox per symptom, arranged in 3 columns."""
        columns = 3
        for index, symptom in enumerate(self.available_symptoms):
            var = tk.BooleanVar(value=False)
            self.symptom_vars[symptom] = var

            checkbox = ttk.Checkbutton(self.symptom_container, text=symptom, variable=var)
            row = index // columns
            column = index % columns
            checkbox.grid(row=row, column=column, sticky="w", padx=12, pady=3)

        if not self.available_symptoms:
            tk.Label(self.symptom_container,
                     text="No symptoms could be loaded from the knowledge base.",
                     bg="white", fg="#8a1f1f").grid(row=0, column=0, padx=10, pady=10)

    def get_selected_symptoms(self):
        """Returns a list of the symptom names whose checkbox is currently checked."""
        return [symptom for symptom, var in self.symptom_vars.items() if var.get()]

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------
    def _validate_age(self):
        """
        Validates the Age field.
        Returns True if the field is empty (age is optional) or a valid
        non-negative integer. Returns False and shows a message otherwise.
        """
        age_text = self.age_entry.get().strip()
        if age_text == "":
            return True  # age is optional - only for display purposes

        if not age_text.isdigit():
            messagebox.showerror("Invalid Age", "Please enter a valid age.")
            return False

        age_value = int(age_text)
        if age_value <= 0 or age_value > 130:
            messagebox.showerror("Invalid Age", "Please enter a valid age.")
            return False

        return True

    # ------------------------------------------------------------------
    # Main action: Diagnose
    # ------------------------------------------------------------------
    def diagnose(self):
        """
        Collects the selected symptoms and patient info, then delegates
        all reasoning to InferenceEngine.diagnose(). This method only
        handles input collection, validation, and displaying the output -
        it never decides a diagnosis itself.
        """
        if self.engine is None:
            self._show_engine_load_error()
            return

        if not self._validate_age():
            return

        selected_symptoms = self.get_selected_symptoms()
        if not selected_symptoms:
            messagebox.showwarning("No Symptoms Selected",
                                    "Please select at least one symptom.")
            return

        patient_name = self.name_entry.get().strip() or NOT_SPECIFIED
        age_text = self.age_entry.get().strip() or NOT_SPECIFIED

        try:
            results = self.engine.diagnose(selected_symptoms)
            trace = self.engine.get_reasoning_trace()
        except Exception:
            # Any unexpected error inside the engine should never crash the
            # GUI or expose a raw traceback to the user.
            messagebox.showerror(
                "Diagnosis Error",
                "An unexpected error occurred while processing the diagnosis.\n"
                "Please check your inputs and try again."
            )
            return

        self.display_results(results, patient_name, age_text, selected_symptoms)
        self.display_reasoning(trace)

    # ------------------------------------------------------------------
    # Displaying results (Possible Conditions area)
    # ------------------------------------------------------------------
    def display_results(self, results, patient_name, age_text, selected_symptoms):
        """
        Renders a structured, color-tagged summary followed by one
        detailed block per possible condition, using only the fields
        actually returned by InferenceEngine.diagnose(). Any field that
        is missing from a result is shown as "Not specified" rather than
        being invented.
        """
        text = self.results_text
        text.configure(state=tk.NORMAL)
        text.delete("1.0", tk.END)

        # --- Diagnosis summary header ---
        text.insert(tk.END, "DIAGNOSIS SUMMARY\n", "summary_title")

        text.insert(tk.END, "Patient Information:\n", "label")
        text.insert(tk.END, f"  Name: {patient_name}\n", "normal")
        text.insert(tk.END, f"  Age: {age_text}\n\n", "normal")

        text.insert(tk.END, "Selected Symptoms:\n", "label")
        for symptom in selected_symptoms:
            text.insert(tk.END, f"  \u2022 {symptom}\n", "bullet")
        text.insert(tk.END, "\n", "normal")

        # --- Condition count banner ---
        if not results:
            text.insert(tk.END, " NO MATCHING CONDITION FOUND \n", "no_match_banner")
            text.insert(
                tk.END,
                "\nThe selected symptoms did not completely satisfy any rule "
                "in the knowledge base. This does not mean the patient is "
                "healthy - it only means no available rule fully matched. "
                "Try selecting additional symptoms or consult a medical "
                "professional directly.\n",
                "normal"
            )
        else:
            count_label = f" {len(results)} POSSIBLE CONDITION(S) FOUND "
            text.insert(tk.END, count_label + "\n", "count_banner")
            text.insert(tk.END, "\n", "normal")

            for index, result in enumerate(results, start=1):
                self._insert_condition_block(text, index, result)

        text.configure(state=tk.DISABLED)

    def _insert_condition_block(self, text, index, result):
        """
        Inserts one fully formatted "Possible Condition" block using only
        the fields actually present in the result dictionary returned by
        InferenceEngine.diagnose():
            disease_name, matched_rule_id, matched_conditions,
            explanation, specialist, precautions, note
        """
        disease_name = result.get("disease_name") or NOT_SPECIFIED
        rule_id = result.get("matched_rule_id") or NOT_SPECIFIED
        matched_conditions = result.get("matched_conditions") or []
        explanation = result.get("explanation") or NOT_SPECIFIED
        specialist = result.get("specialist") or NOT_SPECIFIED
        precautions = result.get("precautions") or []
        note = result.get("note")

        separator = "=" * 48

        text.insert(tk.END, separator + "\n", "separator")
        text.insert(tk.END, f"{index}. POSSIBLE CONDITION: {disease_name}\n",
                    "condition_heading")
        text.insert(tk.END, separator + "\n\n", "separator")

        text.insert(tk.END, "Matched Rule:\n", "subheading")
        text.insert(tk.END, f"  {rule_id}\n\n", "normal")

        text.insert(tk.END, "Conditions Required:\n", "subheading")
        if matched_conditions:
            for condition in matched_conditions:
                text.insert(tk.END, f"  \u2022 {condition}\n", "bullet")
        else:
            text.insert(tk.END, f"  {NOT_SPECIFIED}\n", "normal")
        text.insert(tk.END, "\n", "normal")

        text.insert(tk.END, "Why this condition was suggested:\n", "subheading")
        text.insert(tk.END, f"  {explanation}\n\n", "normal")

        text.insert(tk.END, "Suggested Specialist:\n", "subheading")
        text.insert(tk.END, f"  {specialist}\n\n", "normal")

        text.insert(tk.END, "General Precautions:\n", "subheading")
        if precautions:
            for precaution in precautions:
                text.insert(tk.END, f"  \u2022 {precaution}\n", "bullet")
        else:
            text.insert(tk.END, f"  {NOT_SPECIFIED}\n", "normal")
        text.insert(tk.END, "\n", "normal")

        if note:
            text.insert(tk.END, "Important Note:\n", "subheading")
            text.insert(tk.END, f"  {note}\n", "note")

        text.insert(tk.END, "\n" + ("-" * 48) + "\n\n", "separator")

    def display_reasoning(self, trace):
        """Renders the step-by-step Forward Chaining trace from the engine, unmodified."""
        if not trace:
            content = "No reasoning trace is available."
        else:
            content = "\n".join(trace)
        self._set_plain_text(self.reasoning_text, content)

    @staticmethod
    def _set_plain_text(text_widget, content):
        """Safely writes plain text into a read-only Text widget."""
        text_widget.configure(state=tk.NORMAL)
        text_widget.delete("1.0", tk.END)
        text_widget.insert(tk.END, content)
        text_widget.configure(state=tk.DISABLED)

    def _reset_results_text(self):
        """Sets the Possible Conditions area back to its initial placeholder text."""
        text = self.results_text
        text.configure(state=tk.NORMAL)
        text.delete("1.0", tk.END)
        text.insert(tk.END, "No diagnosis has been run yet.\n\n", "label")
        text.insert(
            tk.END,
            "Select one or more symptoms above and click \"Diagnose\" to "
            "see possible conditions here.",
            "normal"
        )
        text.configure(state=tk.DISABLED)

    def _reset_text_widgets(self):
        """Resets both the results area and the reasoning trace area."""
        self._reset_results_text()
        self._set_plain_text(
            self.reasoning_text,
            "The AI reasoning trace will appear here after you run a diagnosis."
        )

    # ------------------------------------------------------------------
    # Clear / Exit
    # ------------------------------------------------------------------
    def clear_form(self):
        """Resets the entire form: patient info, symptoms, and results."""
        self.name_entry.delete(0, tk.END)
        self.age_entry.delete(0, tk.END)

        for var in self.symptom_vars.values():
            var.set(False)

        self._reset_text_widgets()

    def exit_application(self):
        """Closes the application after asking the user to confirm."""
        confirmed = messagebox.askyesno("Exit", "Are you sure you want to exit?")
        if confirmed:
            self.root.destroy()

    # ------------------------------------------------------------------
    # Error display helpers
    # ------------------------------------------------------------------
    def _show_engine_load_error(self):
        """
        Shown when InferenceEngine could not be created at startup
        (e.g. rules.json missing or invalid). The technical detail is
        kept only for developers (printed to the console); the user only
        ever sees a friendly message.
        """
        if self.engine_error:
            print(f"[DEBUG] Knowledge base load error: {self.engine_error}")

        messagebox.showerror(
            "Knowledge Base Error",
            "Unable to load the medical knowledge base.\n"
            "Please check the project files."
        )


def main():
    root = tk.Tk()
    app = MedicalDiagnosisGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()