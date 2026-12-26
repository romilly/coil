# Add a primitive

A primitive is a function that the runtime provides, such as `+` or `first`. This guide adds `bit-not`, which COIL does not have. It changes every bit of a number.

Set up a copy of COIL first, as described in [For developers](developers.md).

## 1. Write the tests

Add the new cases to `PROGRAMS` in `tests/shared_programs.py`, with the output you expect:

```text
"(bit-not 5)": "-6",
"(bit-not 1 2)": "error",
"(bit-not true)": "error",
```

Every version of COIL runs these programs, and so does Clojure. Check your expected results against Clojure first:

```bash
pytest tests/test_against_clojure.py -k bit-not
```

These pass, because Clojure already has `bit-not`. If your primitive is not in Clojure, define it in `tests/run_programs.clj`, as `write-character` is.

Now run the interpreter's tests. The first case should fail:

```bash
pytest tests/test_shared_programs.py -k bit-not
```

## 2. Add it to the interpreter

In `src/coil/primitives.py`, write the function:

```text
def bit_not(number: int) -> int:
    return ~number
```

Then add it to the `PRIMITIVES` table:

```text
"bit-not": on_integers(bit_not),
```

`on_integers` refuses any argument that is not an integer. If a primitive takes other values, use `Primitive`. If its result might not fit in 31 bits, pass it through `wrap`.

The interpreter's tests should now pass.

## 3. Add it to the runtime

Write the assembly in `src/coil/runtime/arithmetic.s`:

```text
# bit_not: the word for n is 2n + 1. Changing every bit of n gives -n - 1, and
# the word for that is -2n - 1, which is the first word negated.
bit_not:
        li      t0, 1
        bne     a0, t0, stop_with_error
        jal     t6, pop_integer
        neg     a0, t0
        ret
```

A primitive finds its arguments on the stack, and their count in `a0`. It must remove them, and leave its result in `a0`. [Memory and calls](memory-and-calls.md) gives the rules.

Then give it a value that programs can use, in `src/coil/runtime/primitives.s`:

```text
bit_not_cell:
        .word   bit_not
        .word   EMPTY_LIST
        .equ    bit_not_value, bit_not_cell + FUNCTION_TAG
        .global bit_not_value
```

## 4. Tell the compiler

Add a line to the `primitives` table near the end of `src/coil/compiler.clj`:

```text
(bit-not bit_not_value)
```

## 5. Run all the tests

```bash
pytest
```

If the runtime now uses an instruction that COIL's assembler does not have, `test_whole_runtime_has_the_right_code` fails. Add the instruction to the table in `src/coil/assembler.clj`, with a test. [The assembler](assembler.md) lists the ones it has.

Finally, add the primitive to [the language reference](language.md).

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
