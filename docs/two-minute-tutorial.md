# Two Minute Tutorial

You will install COIL and run a few small programs. You need only Python 3.12 or later.

## Install COIL

```bash
python3 -m venv coil-tutorial
source coil-tutorial/bin/activate
pip install git+https://github.com/romilly/coil.git
```

## Run a program

Start `python`, or open a Jupyter notebook, and type:

```python
from coil.interpreter import Interpreter

coil = Interpreter()
print(coil.run("(+ 1 2)"))
```

COIL answers:

```text
3
```

In COIL you write the operation first, then the values it works on, all in round brackets.

## Define a function

```python
print(coil.run("(defn square [n] (* n n)) (square 7)"))
```

```text
49
```

The interpreter remembers `square`, so you can use it again:

```python
print(coil.run("(square (square 3))"))
```

```text
81
```

## Try a list

```python
print(coil.run("(cons 1 '(2 3))"))
```

```text
(1 2 3)
```

The quote mark tells COIL to treat `(2 3)` as a list, not as a function call.

## Make a mistake

```python
print(coil.run("(first 5)"))
```

```text
error
```

`first` needs a list, and 5 is not one.

You have now run COIL programs with the interpreter. In the [Five Minute Tutorial](five-minute-tutorial.md), you will compile one.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
