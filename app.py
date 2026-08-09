import tkinter as tk

from gui import MedicalDiagnosisGUI


def main():
    """Start the Medical Diagnosis Expert System."""
    root = tk.Tk()
    MedicalDiagnosisGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()