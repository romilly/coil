# Arithmetic and comparison. The word for the number n is 2n + 1.
#
# Each routine finds its arguments on the stack, with the last one on top,
# and their count in a0. It removes them and returns its result in a0.

        .include "values.inc"

# Take the value on top of the stack, which must be an integer.
        .macro  pop_integer register
        lw      \register, 0(sp)
        addi    sp, sp, 4
        andi    t6, \register, 1        # only integers have this bit set
        beqz    t6, stop_with_error
        .endm

        .text

# add: the total starts at the word for 0. Adding two words also adds their
# two tag bits, so take one away.
        .globl add
add:
        li      a1, 1                   # the total
add_next:
        beqz    a0, return_a1
        pop_integer t0
        add     a1, a1, t0
        addi    a1, a1, -1
        addi    a0, a0, -1
        j       add_next

return_a1:
        mv      a0, a1
        ret

# multiply: the total starts at the word for 1. Multiplying 2m by n gives
# 2mn, which only needs its tag bit.
        .globl multiply
multiply:
        li      a1, 3                   # the total
multiply_next:
        beqz    a0, return_a1
        pop_integer t0
        addi    a1, a1, -1              # 2m
        srai    t0, t0, 1               # n
        mul     a1, a1, t0
        addi    a1, a1, 1
        addi    a0, a0, -1
        j       multiply_next

# subtract: a single number is taken from 0. Otherwise add up all but the
# first, and take that total from the first.
        .globl subtract
subtract:
        beqz    a0, stop_with_error
        li      a1, 1                   # the total, starting from 0
        li      t1, 1
        beq     a0, t1, subtract_single
subtract_next:
        pop_integer t0
        add     a1, a1, t0
        addi    a1, a1, -1
        addi    a0, a0, -1
        bne     a0, t1, subtract_next
        pop_integer t0                  # the first number
        sub     a0, t0, a1              # the two tag bits cancel out
        addi    a0, a0, 1
        ret
subtract_single:
        pop_integer t0
        sub     a0, a1, t0
        addi    a0, a0, 1
        ret

# Take two numbers off the stack and remove their tags. The first goes in a1
# and the second, which must not be 0, in a2.
        .macro  pop_two_numbers
        li      t0, 2
        bne     a0, t0, stop_with_error
        pop_integer a2
        pop_integer a1
        srai    a2, a2, 1
        srai    a1, a1, 1
        beqz    a2, stop_with_error
        .endm

# quotient: RISC-V rounds towards zero, as COIL does.
        .globl quotient
quotient:
        pop_two_numbers
        div     a0, a1, a2
        j       tag_integer

        .globl remainder
remainder:
        pop_two_numbers
        rem     a0, a1, a2
        # Falls through to tag_integer.

tag_integer:
        slli    a0, a0, 1
        addi    a0, a0, 1
        ret

# is_less: look at the numbers from last to first, comparing each one with the
# number after it. Tagging does not change their order.
        .globl is_less
is_less:
        beqz    a0, stop_with_error
        li      a1, TRUE                # the result, unless a pair disagrees
        pop_integer a2                  # the number after
is_less_next:
        addi    a0, a0, -1
        beqz    a0, return_a1
        pop_integer t0
        blt     t0, a2, is_less_in_order
        li      a1, FALSE
is_less_in_order:
        mv      a2, t0
        j       is_less_next

# equal: the values may be of any kind. Two values are equal if their words
# are the same. Lists with items will need more than this.
        .globl equal
equal:
        beqz    a0, stop_with_error
        li      a1, TRUE                # the result, unless a value differs
        lw      a2, 0(sp)               # the last value
        addi    sp, sp, 4
equal_next:
        addi    a0, a0, -1
        beqz    a0, return_a1
        lw      t0, 0(sp)
        addi    sp, sp, 4
        beq     t0, a2, equal_next
        li      a1, FALSE
        j       equal_next
