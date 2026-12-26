# Finding out what kind of value something is.

        .include "values.inc"

        .text

        .globl return_true
return_true:
        li      a0, TRUE
        ret

        .globl return_false
return_false:
        li      a0, FALSE
        ret

# is_list: an empty list counts too, but it has no tag.
        .globl is_list
is_list:
        li      t0, 1
        bne     a0, t0, stop_with_error
        lw      a0, 0(sp)
        addi    sp, sp, 4
        li      t0, EMPTY_LIST
        beq     a0, t0, return_true
        andi    a0, a0, 7
        li      t0, LIST_TAG
        beq     a0, t0, return_true
        j       return_false

        .globl is_symbol
is_symbol:
        li      t0, 1
        bne     a0, t0, stop_with_error
        lw      a0, 0(sp)
        addi    sp, sp, 4
        andi    a0, a0, 7
        li      t0, SYMBOL_TAG
        beq     a0, t0, return_true
        j       return_false

        .globl is_integer
is_integer:
        li      t0, 1
        bne     a0, t0, stop_with_error
        lw      a0, 0(sp)
        addi    sp, sp, 4
        andi    a0, a0, 1
        bnez    a0, return_true
        j       return_false
