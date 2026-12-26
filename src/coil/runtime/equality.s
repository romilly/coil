# Comparing values of any kind.

        .include "values.inc"

        .text

# equal: compare the last value with each of the others.
        .globl equal
equal:
        beqz    a0, stop_with_error
        mv      a3, ra                  # the return address waits here
        mv      a2, a0                  # how many values are left
        li      a5, TRUE                # the result, unless a value differs
        lw      a4, 0(sp)               # the last value
        addi    sp, sp, 4
equal_next:
        addi    a2, a2, -1
        beqz    a2, equal_done
        lw      a0, 0(sp)
        addi    sp, sp, 4
        mv      a1, a4
        call    same_value
        bnez    a0, equal_next
        li      a5, FALSE
        j       equal_next
equal_done:
        mv      a0, a5
        jr      a3

# same_value: say whether the values in a0 and a1 are the same. It uses t0
# and t1, and calls itself to compare the items of lists.
same_value:
        beq     a0, a1, return_true
        andi    t0, a0, 7
        andi    t1, a1, 7
        bne     t0, t1, return_false    # they are of different kinds
        li      t1, LIST_TAG
        beq     t0, t1, same_list
        li      t1, SYMBOL_TAG
        bne     t0, t1, return_false
        # Two symbols are the same if they have the same characters.
        lw      a0, CHARACTERS(a0)
        lw      a1, CHARACTERS(a1)
        j       same_value
same_list:
        addi    sp, sp, -12
        sw      ra, 8(sp)
        sw      a0, 4(sp)
        sw      a1, 0(sp)
        lw      a0, FIRST(a0)
        lw      a1, FIRST(a1)
        call    same_value
        mv      t0, a0
        lw      a1, 0(sp)
        lw      a0, 4(sp)
        lw      ra, 8(sp)
        addi    sp, sp, 12
        beqz    t0, return_false
        lw      a0, REST(a0)
        lw      a1, REST(a1)
        j       same_value
