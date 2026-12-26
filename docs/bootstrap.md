# How COIL builds itself

COIL's compiler is written in COIL. That raises a question: what compiles the compiler the first time?

## Starting off

The answer is an interpreter. It is a short Python program that runs COIL directly, without compiling it. The compiler is a COIL program like any other, so the interpreter can run it.

The bootstrap has three steps:

1. The interpreter runs the compiler, and gives it the compiler's own source to compile. The result is assembly A.
2. A is built into a program: a compiler in machine code.
3. That compiler is given the same source. The result is assembly B.

If A and B are identical, the compiler has reproduced itself.

## Why identical output matters

The interpreter and the compiled compiler do the same job in very different ways. One is Python, and the other is RISC-V machine code using COIL's own memory manager. Compiling the compiler takes a great many steps, so a mistake in any part of the system is likely to change the result.

It is not a proof. A compiler could have a mistake that it faithfully reproduces in itself. So COIL is checked in other ways too:

- The same small programs run in the interpreter, under QEMU, on the Pico and in Clojure, and must give the same results.
- The compiler also runs under Clojure, and must write the same assembly there for those programs.
- COIL's assembler must give the same machine code as the GNU assembler.

For A and B to be the same, the compiler must also be predictable. That is why COIL evaluates arguments from left to right, and why the labels it makes are simply numbered in order.

## Doing without the PC's tools

A compiler that writes assembly still needs an assembler. At first that was the GNU assembler, on the PC. Now COIL has its own, also written in COIL, and the Pico can run both. It can compile the compiler, assemble it, and run the result.

One part was still built on the PC: the runtime, which is the small amount of assembly written by hand. The Pico can now assemble that as well. It takes less than 4 seconds.

The last check brings everything together. The Pico assembles a runtime. The compiler and the assembler, in COIL's own machine code, then run on that runtime and build it again. The two copies are identical.

## What the PC still does

- It makes the first copies of the compiler, the assembler and the runtime. Any language that builds itself needs a first copy from somewhere.
- Its debugger loads programs, and carries the text from each step to the next.
- Normal builds use the GNU tools, because they are faster.

To try this yourself, see [Build a program on the Pico](build-on-the-pico.md).

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
