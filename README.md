# COIL

COIL (Compiler Oriented Interpretive Language) is a small functional language with Clojure-style syntax. Its compiler will be written in COIL itself and will run on the RISC-V cores of a Raspberry Pi Pico 2.

The project is educational: a student should be able to read all of it. When readability and speed conflict, readability wins.

**Status:** the Python interpreter (`src/coil`) is working. The compiler is next. See the [project brief](plan/PROJECT_BRIEF.md) for the design and milestones.

## Development

You need Python 3.12 or later.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-test.txt
pip install -e .
pytest
```

## Licence

[MIT](LICENSE)
