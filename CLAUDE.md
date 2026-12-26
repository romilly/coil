# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**COIL** (Compiler Oriented Interpretive Language) is a small functional language with Clojure-style syntax. Its compiler is written in COIL and targets the RISC-V cores of a Pimoroni Pico Plus 2 W.

Read `plan/PROJECT_BRIEF.md` before planning or designing anything. It holds the language rules, runtime design, milestones and open questions.

**When readability and speed conflict, readability wins.** A student should be able to read all of the code.

## Working on COIL

- Choose the simplest solution that works.
- Do not add a command-line interface unless asked. Python code should also work when pasted into a Jupyter notebook.
- Write the test first, and take small steps.
- Say plainly when something is uncertain. Check RP2350 details against the datasheet, not memory.
- Keep functions short, and use full words for names.
- Comment on why, not what. Assembly is the exception: explain each block.
- The Python interpreter is the executable specification, so it must follow the language rules exactly, including integer wrapping.
- Do not copy code from GPL projects. COIL is MIT-licensed.

## Testing

`tests/shared_programs.py` holds one shared set of small programs, with expected output. It runs through a single interface, `run(source) -> output`. It has three implementations: the Python interpreter, compiled code under QEMU, and compiled code on the Pico Plus 2 W.

`tests/test_against_clojure.py` runs the same programs through the installed Clojure. Compatibility with Clojure matters more than a simple compiler, so add to its `KNOWN_DIFFERENCES` only when the brief calls for a difference. These tests are skipped if Clojure is not installed.

## Layout

- `src/coil/` - Python package
- `tests/` - tests
- `plan/` - project brief and plans
- `docs/` - documentation, published by GitHub Pages. Keep it in step with the code
