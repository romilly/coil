# Two Minute Tutorial

You will install COIL and try it out. You need only Python 3.12 or later.

## Install COIL

```bash
python3 -m venv coil-tutorial
source coil-tutorial/bin/activate
pip install git+https://github.com/romilly/coil.git
```

## Start it

```bash
python -m coil
```

COIL shows its prompt, `coil>`, and waits for you. Type `(+ 1 2)` and press Enter:

```text
coil> (+ 1 2)
3
```

In COIL you write the operation first, then the values it works on, all in round brackets.

## Define a function

```text
coil> (defn square [n] (* n n))
<function>
coil> (square 7)
49
coil> (square (square 3))
81
```

`defn` gives a function a name, and COIL remembers it.

## Make a mistake

```text
coil> (squar 7)
error: squar has no value
```

Nothing is broken. Press the up arrow to bring the line back, correct it, and press Enter.

## Leave

Press Ctrl-D.

## Where next?

- [First steps in COIL](first-steps.md) shows you more of the language.
- The [Five Minute Tutorial](five-minute-tutorial.md) compiles a program for a real kind of processor.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
