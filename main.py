"""
Main Application Entry Point for Algebra Intelligent Tutoring System (ITS)

How to run in PyCharm:
1. Open the 'algebra_its_project' folder in PyCharm.
2. Select your Python interpreter (Python 3.8+).
3. Right-click on 'main.py' and select 'Run 'main''.
4. Alternatively, execute: `python main.py` in the terminal.
5. To run in terminal/CLI mode: `python main.py --cli`
"""

import sys
import os
import argparse
import tkinter as tk

# Ensure project directory is in python search path
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from gui.app import AlgebraITSApp
import cli


def main():
    parser = argparse.ArgumentParser(
        description="Algebra Intelligent Tutoring System (ITS)"
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Launch the interactive terminal/CLI tutor instead of the desktop GUI"
    )
    parser.add_argument(
        "--owl",
        type=str,
        default=None,
        help="Custom path to the OWL ontology file (default: ./algebra_its.owl)"
    )
    args = parser.parse_args()

    if args.cli:
        cli.main()
    else:
        try:
            root = tk.Tk()
            app = AlgebraITSApp(root, owl_path=args.owl)
            root.mainloop()
        except tk.TclError as e:
            print(f"[!] Could not initialize Tkinter graphical interface: {e}")
            print("[i] Launching interactive Command-Line Interface (CLI) fallback...\n")
            cli.main()


if __name__ == "__main__":
    main()
