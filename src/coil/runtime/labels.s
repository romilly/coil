# Labels: symbols such as L1 and L2.

        .include "values.inc"

        .data
        .balign 4
label_count:                            # how many labels there are so far
        .word   0

        .text

# new_label: build the list of characters from the last digit to the first,
# then put an L in front. The return address waits in a3.
        .globl new_label
new_label:
        bnez    a0, stop_with_error
        mv      a3, ra
        la      t0, label_count
        lw      a2, 0(t0)
        addi    a2, a2, 1               # the digits still to add
        sw      a2, 0(t0)
        li      a1, EMPTY_LIST          # the characters so far
new_label_next:
        li      t1, 10
        rem     a0, a2, t1
        div     a2, a2, t1
        slli    a0, a0, 1
        addi    a0, a0, 97              # the tagged code of 0: 2 x 48 + 1
        call    prepend
        mv      a1, a0
        bnez    a2, new_label_next
        li      a0, 153                 # the tagged code of L: 2 x 76 + 1
        call    prepend
        mv      ra, a3
        j       make_symbol
