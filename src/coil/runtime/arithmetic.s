# Arithmetic, bit operations and comparison. The word for the number n is 2n + 1.

        .include "primitives.inc"

        .text

# add: the total starts at the word for 0. Adding two words also adds their
# two tag bits, so take one away.
        primitive add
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
        primitive multiply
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
        primitive subtract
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
# and the second in a2.
        .macro  pop_two_numbers
        li      t0, 2
        bne     a0, t0, stop_with_error
        pop_integer a2
        pop_integer a1
        srai    a2, a2, 1
        srai    a1, a1, 1
        .endm

# quotient: RISC-V rounds towards zero, as COIL does.
        primitive quotient
        pop_two_numbers
        beqz    a2, stop_with_error     # nothing can be divided by 0
        div     a0, a1, a2
        j       tag_integer

        primitive remainder
        pop_two_numbers
        beqz    a2, stop_with_error     # nothing can be divided by 0
        rem     a0, a1, a2
        # Falls through to tag_integer.

tag_integer:
        slli    a0, a0, 1
        addi    a0, a0, 1
        ret

# bit_and and bit_or: the tag bits are all 1, so the result has its tag too.
# Both need at least two numbers, as in Clojure.
        primitive bit_and
        li      t0, 2
        blt     a0, t0, stop_with_error
        li      a1, -1                  # the result: every bit is 1 so far
bit_and_next:
        beqz    a0, return_a1
        pop_integer t0
        and     a1, a1, t0
        addi    a0, a0, -1
        j       bit_and_next

        primitive bit_or
        li      t0, 2
        blt     a0, t0, stop_with_error
        li      a1, 0                   # the result: every bit is 0 so far
bit_or_next:
        beqz    a0, return_a1
        pop_integer t0
        or      a1, a1, t0
        addi    a0, a0, -1
        j       bit_or_next

# shift_left and shift_right: as in Clojure, only the lowest 6 bits of the
# amount count. RISC-V uses only the lowest 5, so deal with amounts of more
# than 31 first.
        primitive shift_left
        pop_two_numbers
        andi    a2, a2, 63
        li      t0, 31
        bleu    a2, t0, shift_left_now
        li      a1, 0                   # every bit is shifted out
shift_left_now:
        sll     a0, a1, a2
        j       tag_integer

        primitive shift_right
        pop_two_numbers
        andi    a2, a2, 63
        li      t0, 31
        bleu    a2, t0, shift_right_now
        mv      a2, t0                  # this leaves only copies of the sign
shift_right_now:
        sra     a0, a1, a2
        j       tag_integer

# is_less: look at the numbers from last to first, comparing each one with the
# number after it. Tagging does not change their order.
        primitive is_less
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
