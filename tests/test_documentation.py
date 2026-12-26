"""Checks that the examples in the documentation work, and that its links lead somewhere.

The examples that need a Pico are in test_documentation_on_pico.py.
"""

import re
import shutil
from pathlib import Path

import pytest
from hamcrest import assert_that, empty, equal_to

from coil.adapters.program_builder import ASSEMBLER
from coil.interpreter import Interpreter
from tests.documentation import (
    DOCS,
    code_blocks,
    run_python_examples,
    run_repl_examples,
)

README = DOCS.parent / "README.md"
SITE = "https://romilly.github.io/coil/"
REPOSITORY = "https://github.com/romilly/coil/blob/main/"
RESULT = "; => "


@pytest.mark.parametrize(
    "page", ["repl.md", "five-minute-tutorial.md", "installation.md"]
)
def test_python_examples_print_what_the_page_says(page: str) -> None:
    if page != "repl.md" and (
        shutil.which("qemu-system-riscv32") is None
        or shutil.which("riscv64-unknown-elf-as") is None
    ):
        pytest.skip("QEMU or the RISC-V assembler is not installed")
    printed, expected = run_python_examples(page)
    assert_that(printed, equal_to(expected))


@pytest.mark.parametrize("page", ["two-minute-tutorial.md", "first-steps.md", "repl.md"])
def test_repl_examples_show_what_the_page_says(page: str) -> None:
    screen, expected = run_repl_examples(page)
    assert_that(screen, equal_to(expected))


def coil_examples() -> list[tuple[str, str]]:
    """Return each COIL example with its result. It may take up several lines."""
    examples: list[tuple[str, str]] = []
    for page in sorted(DOCS.glob("*.md")):
        for language, code in code_blocks(page.name):
            if language == "clojure":
                source = ""
                for line in code.splitlines():
                    expression, arrow, result = line.partition(RESULT)
                    source += expression + "\n"
                    if arrow:
                        examples.append((source, result.strip()))
                        source = ""
    return examples


@pytest.mark.parametrize(("source", "result"), coil_examples())
def test_coil_example_gives_the_result_shown(source: str, result: str) -> None:
    assert_that(Interpreter().run(source), equal_to(result))


def test_assembler_example_gives_the_output_shown() -> None:
    (_, assembly), (_, machine_code), *_ = code_blocks("assembler.md")
    output = Interpreter().run(ASSEMBLER.read_text(), assembly)
    assert_that(output, equal_to(machine_code))


@pytest.mark.parametrize(
    "page", [README, *sorted(DOCS.glob("*.md"))], ids=lambda page: page.name
)
def test_links_lead_somewhere(page: Path) -> None:
    targets = re.findall(r"\]\(([^)\s]+)\)", page.read_text())
    broken = [target for target in targets if not leads_somewhere(target, page)]
    assert_that(broken, empty())


def leads_somewhere(target: str, page: Path) -> bool:
    """Check links to this project. Other sites are not checked."""
    place, _, heading = target.partition("#")
    if place.startswith(SITE):
        path = DOCS / f"{place.removeprefix(SITE) or 'index'}.md"
    elif place.startswith(REPOSITORY):
        path = README.parent / place.removeprefix(REPOSITORY)
    elif place.startswith("http"):
        return True
    else:
        path = page.parent / place if place else page
    return path.exists() and (not heading or heading in headings_of(path))


def headings_of(page: Path) -> list[str]:
    """Return the page's headings in the form that links use."""
    headings = re.findall(r"^#+ (.*)$", page.read_text(), re.MULTILINE)
    return [re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-") for text in headings]
