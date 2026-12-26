# COIL

Most compilers are far too big to read. COIL is for students and curious programmers who want to follow a whole language, from its source text to machine code running on a real chip.

![A program goes through the compiler and the assembler, both written in COIL, and runs on the Pico](docs/images/overview.svg)

COIL is a small functional language that looks like Clojure. Its compiler and its assembler are written in COIL, and can build themselves on a Pimoroni Pico Plus 2 W, a small RISC-V board. You can try it without the board.

## Get started

- [Two Minute Tutorial](https://romilly.github.io/coil/two-minute-tutorial): try COIL at its own prompt. You need only Python.
- [First steps in COIL](https://romilly.github.io/coil/first-steps): learn the language in about ten minutes.
- [Five Minute Tutorial](https://romilly.github.io/coil/five-minute-tutorial): compile a program, and run it on an emulated processor.
- [Run COIL on a Pico Plus 2 W](https://romilly.github.io/coil/run-on-a-pico)

## Install

```bash
pip install git+https://github.com/romilly/coil.git
```

You need Python 3.12 or later. [Installation](https://romilly.github.io/coil/installation) covers the optional tools.

## Documentation

[Full documentation](https://romilly.github.io/coil/) ·
[How the compiler works](https://romilly.github.io/coil/how-the-compiler-works) ·
[For developers](https://romilly.github.io/coil/developers)

## Licence

[MIT](LICENSE)
