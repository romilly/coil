# The REPL

The REPL is a prompt where you can try out COIL. It reads what you type, evaluates it, prints the value, and waits for more. The name stands for "read, evaluate, print, loop".

It uses the interpreter, so it needs only Python, and it runs on your computer. It does not use the compiler or the Pico.

## Starting and leaving

```bash
python -m coil
```

Press Ctrl-D to leave. On Windows, press Ctrl-Z and then Enter. COIL has not been tried on Windows.

To start the REPL from Python instead:

```text
from coil.repl import repl

repl()
```

## What it prints

The value of each expression is printed on its own line, even if there are several in one entry. Definitions last until you leave.

```text
coil> (def x 5) (+ x 1)
5
6
```

Anything that an expression writes comes before its value:

```text
coil> (write-character 65)
A
nil
```

The text appears when the expression has finished.

## Entries of more than one line

If any brackets are still open when you press Enter, the prompt changes to `...`, and you can carry on. An empty line abandons the entry.

```text
coil> (defn double [n]
  ...   (+ n n))
<function>
coil> (double 21)
42
```

## Keys

| Key | What it does |
|---|---|
| Up and down arrows | bring back earlier lines |
| Left and right arrows | move along the line, to change it |
| Ctrl-C | abandons what you are typing, or stops a program that is running |
| Ctrl-D | leaves the REPL |

## Mistakes

After a mistake, the REPL explains what went wrong and gives you a new prompt. Definitions made before the mistake are kept.

```text
coil> (first 5)
error: 5 is not a list
coil> (quot 1 0)
error: a number cannot be divided by 0
```

| Message | Meaning |
|---|---|
| `squar has no value` | The name is not defined. Check its spelling. |
| `5 is not a function` | The first thing in the brackets must be a function. To write a list, put a quote mark in front. |
| `expected 1 argument, but was given 2` | The function has a different number of inputs. |
| `wrong number of arguments for quot` | The same, for a function that is built in. |
| `badly formed if` | A part of the `if` is missing, or there is one too many. Other special forms have the same message. |
| `a closing bracket is out of place` | There are more closing brackets than opening ones, or the wrong kind. |
| `too many calls inside one another` | A function probably calls itself without ever stopping. |

## Differences from a compiled program

- A compiled program prints only `error` after a mistake, and then stops.
- A compiled program prints the value of its last expression, and only if it has not written anything. The REPL prints every value.
- In the REPL there is no input to read, so `(read-character)` always returns `nil`.

## Running whole programs from Python

In a script or a Jupyter notebook, use the interpreter directly. Its output is the same as that of a compiled program.

```python
from coil.interpreter import Interpreter

coil = Interpreter()
print(coil.run("(defn square [n] (* n n)) (square 7)"))
```

```text
49
```

A second argument to `run` is the text that the program can read:

```python
print(coil.run("(read-character)", "A"))
```

```text
65
```

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
