# Lists. A cell holds the first item and the rest of the list.

        .include "primitives.inc"

        .text

# prepend: make a list whose first item is a0 and whose rest is a1.
# Uses t0.
        .globl prepend
prepend:
        addi    sp, sp, -4
        sw      ra, 0(sp)
        call    make_cell
        addi    a0, a0, LIST_TAG
        lw      ra, 0(sp)
        addi    sp, sp, 4
        ret

        primitive cons
        expect_arguments 2
        pop_list a1
        pop_value a0
        j       prepend

        primitive first
        expect_arguments 1
        pop_list a1
        li      a0, NIL                 # the result for an empty list
        li      t0, EMPTY_LIST
        beq     a1, t0, first_done
        lw      a0, FIRST(a1)
first_done:
        ret

        primitive rest
        expect_arguments 1
        pop_list a0
        li      t0, EMPTY_LIST          # the rest of an empty list is empty
        beq     a0, t0, rest_done
        lw      a0, REST(a0)
rest_done:
        ret

# make_list: start with an empty list, and add the arguments from last to
# first. The return address waits in a3, because the calls change ra.
        primitive make_list
        mv      a3, ra
        mv      a2, a0                  # how many arguments are left
        li      a1, EMPTY_LIST          # the list so far
make_list_next:
        beqz    a2, make_list_done
        pop_value a0
        call    prepend
        mv      a1, a0
        addi    a2, a2, -1
        j       make_list_next
make_list_done:
        mv      a0, a1
        jr      a3

# concat: go through the lists from last to first. Copy each one, so that its
# last cell leads to the result so far.
        primitive concat
        mv      a3, ra
        mv      a2, a0                  # how many lists are left
        li      a1, EMPTY_LIST          # the result so far
concat_next:
        beqz    a2, concat_done
        addi    a2, a2, -1
        pop_list a4                     # the list to copy
        li      t1, EMPTY_LIST
        beq     a4, t1, concat_next
        lw      a0, FIRST(a4)
        call    prepend
        mv      a5, a0                  # the start of the copy
        mv      a6, a0                  # the last cell of the copy
concat_copy_next:
        lw      a4, REST(a4)
        beq     a4, t1, concat_copied
        lw      a0, FIRST(a4)
        call    prepend
        sw      a0, REST(a6)            # attach it to the cell before
        mv      a6, a0
        j       concat_copy_next
concat_copied:
        mv      a1, a5
        j       concat_next
concat_done:
        mv      a0, a1
        jr      a3

# is_empty: the argument must be a list.
        primitive is_empty
        expect_arguments 1
        pop_list a0
        li      t0, EMPTY_LIST
        beq     a0, t0, return_true
        j       return_false
