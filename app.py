"""
app.py

Main entry point for the Medical Diagnosis Expert System.

Run with:
    python app.py
"""

import tkinter as tk

from gui import MedicalDiagnosisGUI


def main():
    """Start the Medical Diagnosis Expert System."""
    root = tk.Tk()
    MedicalDiagnosisGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()