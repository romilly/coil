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

# concat: the result starts as the last list. For each list before it, put
# the items on the stack, then add them to the result from last to first.
# While cells are being made, the items are safe on the stack, and prepend
# takes care of the result.
        primitive concat
        mv      a3, ra
        mv      a2, a0                  # how many lists are left
        li      a1, EMPTY_LIST          # the result so far
        beqz    a2, concat_done
        pop_list a1
        addi    a2, a2, -1
concat_next_list:
        beqz    a2, concat_done
        addi    a2, a2, -1
        pop_list a0                     # the list to add
        li      a4, 0                   # how many items are on the stack
concat_push_next:
        li      t0, EMPTY_LIST
        beq     a0, t0, concat_add_next
        la      t0, stack_limit         # a long list might fill the stack
        bltu    sp, t0, stop_with_error
        lw      t0, FIRST(a0)
        addi    sp, sp, -4
        sw      t0, 0(sp)
        addi    a4, a4, 1
        lw      a0, REST(a0)
        j       concat_push_next
concat_add_next:
        beqz    a4, concat_next_list
        addi    a4, a4, -1
        pop_value a0
        call    prepend
        mv      a1, a0
        j       concat_add_next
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
