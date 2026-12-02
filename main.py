"""
Project-root launcher.

Lets you start the console menu from the project folder, which is the
folder your IDE opens by default:

    py main.py
    python main.py

The real program lives in src/main.py; this file only puts src on the
import path so its sibling modules (tower_of_hanoi, graphs, ...) are
found no matter which folder the command is run from.
"""
import os
import runpy
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
sys.path.insert(0, SRC)

if __name__ == "__main__":
    runpy.run_path(os.path.join(SRC, "main.py"), run_name="__main__")
