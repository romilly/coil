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
        .globl  \name, \name\()_value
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

# Take the value on top of the stack, which must be a list. nil counts as an
# empty list.
        .macro  pop_list register
        pop_value \register
        li      t6, EMPTY_LIST
        beq     \register, t6, 2f
        li      t6, NIL
        bne     \register, t6, 1f
        li      \register, EMPTY_LIST
        j       2f
1:      andi    t6, \register, 7        # look at the tag
        addi    t6, t6, -LIST_TAG
        bnez    t6, stop_with_error
2:
        .endm

# Check how many arguments there are.
        .macro  expect_arguments count
        li      t6, \count
        bne     a0, t6, stop_with_error
        .endm
