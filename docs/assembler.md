# The assembler

`assembler.clj` is a COIL program that turns assembly into RISC-V machine code. It handles everything that the compiler writes, and everything in the runtime. It gives the same machine code as the GNU assembler, with compressed instructions and relaxation turned off.

## Input

The first line is the address where the code will go. The rest is assembly:

```text
536870912
        .global double
double:                         # the number is in a0
        add     a0, a0, a0
        ret
```

- A label is a name followed by a colon, on a line without an instruction.
- `#` starts a comment.
- A name in double quotes may contain any character except a double quote.
- A number is decimal, or hexadecimal if it begins with `0x`, with up to 32 bits. The letters of a hexadecimal number must be lower case.
- `5*2+1` means the word for the COIL integer 5. The compiler writes integers in this way.
- An operand may be a sum or difference of names and numbers, with spaces around each sign, such as `BASE + 4`.

## Output

Each 32-bit word of machine code is a line of 8 hexadecimal digits. After that comes an `.equ` line for each name marked `.global`. For the example above, the output is:

```text
00a50533
00008067
.equ double,0x20000000
```

The `.equ` lines can go in front of another program, which can then use those names.

If there is a mistake in the input, the assembler writes `error` and stops, as any COIL program does.

## Instructions

| Kind | Instructions |
|---|---|
| Arithmetic | `add` `addi` `sub` `mul` `div` `rem` |
| Bits | `and` `andi` `or` `sll` `slli` `sra` `srai` |
| Memory | `lw` `sw` `lbu` `sb` |
| Jumps | `jal` `jalr` `call` |
| Branches | `beq` `bne` `blt` `bge` `bltu` `bgeu` |
| Loading values | `li` `la` |
| Other | `ebreak` `fence` |

These are other ways to write the instructions above:

| Written as | Means |
|---|---|
| `mv a, b` | `addi a, b, 0` |
| `neg a, b` | `sub a, zero, b` |
| `j label` | `jal zero, label` |
| `jr a` | `jalr zero, 0(a)` |
| `ret` | `jalr zero, 0(ra)` |
| `beqz a, label` | `beq a, zero, label` |
| `bnez a, label` | `bne a, zero, label` |
| `bgez a, label` | `bge a, zero, label` |
| `bleu a, b, label` | `bgeu b, a, label` |

Registers have their usual names, such as `a0`, `sp` and `zero`. The registers `gp` and `tp` are left out, because COIL does not use them.

`la` and `call` always take two instructions. `li` takes one if that is enough, and otherwise two.

## Directives

| Directive | Meaning |
|---|---|
| `.word value` | Put a 32-bit word here. |
| `.equ name, value` | Give a name a value. Any names in the value must be defined earlier. |
| `.global name` | Share the name with programs that are assembled later. |
| `.balign size` | Move on to a multiple of 4 or 8 bytes. |
| `.data` | Nothing: the data simply follows the code. |

## Limits

- A branch reaches about 4 KB in either direction, and a jump about 1 MB. Anything further is an error.
- A name in an instruction such as `addi` or `li` must be defined with `.equ` before it is used. Only jumps, branches, `call`, `la` and `.word` can refer to something later.
- Addresses must fit in a COIL integer, so they must be below 0x40000000. That suits the Pico, but not QEMU's board, whose memory begins at 0x80000000.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
