# For developers

This page is for people who want to change COIL.

## Set up

```bash
git clone https://github.com/romilly/coil.git
cd coil
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-test.txt
pip install -e .
sudo apt install qemu-system-misc binutils-riscv64-unknown-elf clojure
```

To test on a board, also follow [Run COIL on a Pico Plus 2 W](run-on-a-pico.md).

## Run the tests

```bash
pytest
```

Tests are skipped if they need something that you do not have: QEMU, the RISC-V tools, Clojure or a debug probe.

| Tests | What they check |
|---|---|
| `test_shared_programs.py` | small programs, in the interpreter |
| `test_repl.py` | the REPL, using a stand-in for the keyboard and screen |
| `test_compiled_under_qemu.py` | the same programs, compiled |
| `test_compiled_on_pico.py` | the same programs on the board, and building programs there |
| `test_against_clojure.py` | that Clojure agrees |
| `test_garbage_collector.py` | small heaps, and collecting whenever a cell is made |
| `test_self_compilation.py` | that the compiler reproduces itself |
| `test_assembler.py` | that COIL's assembler agrees with GNU's |
| `test_documentation.py` | that the examples and links in these pages work |
| `test_documentation_on_pico.py` | the examples that need a board |

With everything installed, the full run takes a few minutes. Test files can run at the same time, in separate processes, but only one process can use the debug probe. So run the files with `pico` in their names together, in one process.

Check the types too:

```bash
pyright src tests
```

## Where things are

| Place | Contents |
|---|---|
| `src/coil/compiler.clj` | the compiler |
| `src/coil/assembler.clj` | the assembler |
| `src/coil/printer.clj` | prints a program's last value |
| `src/coil/interpreter.py` | the interpreter, with `reader.py`, `primitives.py` and `values.py` |
| `src/coil/repl.py` | the REPL |
| `src/coil/runtime/` | the runtime, in assembly, and the linker scripts |
| `src/coil/adapters/` | builds programs, and runs them under QEMU and on the Pico |
| `tests/shared_programs.py` | the small programs, with the output they must give |
| `plan/PROJECT_BRIEF.md` | the design, decisions and plans |

## How we work

- Write a failing test before you change what the code does. New behaviour in the language begins as a program in `tests/shared_programs.py`.
- When readability and speed conflict, readability wins.
- Follow Clojure. If COIL must differ, add the case to `KNOWN_DIFFERENCES` in `tests/test_against_clojure.py`, and to [Differences from Clojure](differences-from-clojure.md).
- The interpreter is the specification, so it must follow the rules of the language exactly.
- Use full words for names, and keep functions short. Comments say why. In assembly, they also explain each block.
- Do not copy code from GPL projects. COIL has the [MIT licence](https://github.com/romilly/coil/blob/main/LICENSE).

[Add a primitive](add-a-primitive.md) takes you through a typical change.

## The documentation

These pages are in `docs/`, and GitHub Pages publishes them from the `main` branch. The tests run their examples. A block of `text` after a Python example is its expected output, and so is anything after `; =>` in a COIL example. A block that begins with `coil>` is typed into the REPL, and must look exactly the same.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
