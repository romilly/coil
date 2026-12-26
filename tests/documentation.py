"""Finds and runs the examples in the documentation."""

import re
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from coil.repl import CARRY_ON, PROMPT
from tests.repl_session import screen_after

DOCS = Path(__file__).parent.parent / "docs"
CODE_BLOCK = re.compile(r"^```(\w+)\n(.*?)^```", re.MULTILINE | re.DOTALL)


def code_blocks(page: str) -> list[tuple[str, str]]:
    """Return the language and the contents of each block of code."""
    return CODE_BLOCK.findall((DOCS / page).read_text())


def run_python_examples(page: str) -> tuple[list[str], list[str]]:
    """Return what the Python on a page prints, and what the page says it prints.

    The output of an example is in a block of text straight after it. Each example can
    use the names from the ones before.
    """
    blocks = code_blocks(page)
    names: dict[str, object] = {}
    printed: list[str] = []
    expected: list[str] = []
    for (language, code), (next_language, output) in zip(
        blocks, [*blocks[1:], ("", "")], strict=True
    ):
        if language == "python":
            console = StringIO()
            with redirect_stdout(console):
                exec(code, names)
            printed.append(console.getvalue().strip())
            expected.append(output.strip() if next_language == "text" else "")
    return printed, expected


def run_repl_examples(page: str) -> tuple[list[str], list[str]]:
    """Return what the REPL shows for the examples on a page, and what the page shows.

    All the examples on a page belong to one session.
    """
    expected = [
        line
        for _, text in code_blocks(page)
        if text.startswith(PROMPT)
        for line in text.splitlines()
    ]
    typed = [
        line[len(PROMPT) :] for line in expected if line.startswith((PROMPT, CARRY_ON))
    ]
    return screen_after(*typed), expected
