# Macros for writing primitives: functions that COIL programs can call.
#
# A primitive finds its arguments on the stack, with the last one on top, and
# their count in a0. It removes them and returns its result in a0.

        .include "values.inc"

# Begin a primitive. This also makes a function value for it, outside the
# heap, called NAME_value.
        .macro  primitive name
        .section .rodata
        .balign 8
\name\()_cell:
        .word   \name, EMPTY_LIST       # its code, and no captured values
        .globl  \name\()_value
        .set    \name\()_value, \name\()_cell + FUNCTION_TAG
        .text
\name:
        .endm

# Take the value on top of the stack.
        .macro  pop_value register
        lw      \register, 0(sp)
        addi    sp, sp, 4
        .endm

# Take the value on top of the stack, which must be an integer.
        .macro  pop_integer register
        pop_value \register
        andi    t6, \register, 1        # only integers have this bit set
        beqz    t6, stop_with_error
        .endm
