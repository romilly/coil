# Finding out what kind of value something is.

        .include "primitives.inc"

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
        primitive is_list
        expect_arguments 1
        pop_value a0
        li      t0, EMPTY_LIST
        beq     a0, t0, return_true
        andi    a0, a0, 7
        li      t0, LIST_TAG
        beq     a0, t0, return_true
        j       return_false

        primitive is_symbol
        expect_arguments 1
        pop_value a0
        andi    a0, a0, 7
        li      t0, SYMBOL_TAG
        beq     a0, t0, return_true
        j       return_false

        primitive is_integer
        expect_arguments 1
        pop_value a0
        andi    a0, a0, 1
        bnez    a0, return_true
        j       return_false
