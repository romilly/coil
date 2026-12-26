"""Starts the REPL, with   python -m coil"""

from contextlib import suppress
from importlib import import_module

from coil.repl import repl

if __name__ == "__main__":
    # Loading this lets the arrow keys edit the line, and bring back earlier ones.
    # Python on Windows does not have it.
    with suppress(ImportError):
        import_module("readline")
    repl()
