# The heap, and its garbage collector.
#
# The heap has two halves, and only one is in use. Cells of two words are
# handed out from it in order. Register s1 holds the address of the next free
# cell, and s3 holds the end of the half that is in use.

        .include "values.inc"

        .text

# make_cell: make a cell from the words in a0 and a1, and return its address
# in a0. This may move every other cell, so a caller must keep its pointers on
# the stack, where the collector updates them. Registers a2 to a4 are not
# changed, but they must not hold pointers.
        .globl make_cell
make_cell:
        .if     ALWAYS_COLLECT == 0     # an option for testing the collector
        bltu    s1, s3, make_cell_now
        .endif
        addi    sp, sp, -12
        sw      ra, 8(sp)
        sw      a0, 4(sp)
        sw      a1, 0(sp)
        call    collect_garbage
        lw      a1, 0(sp)
        lw      a0, 4(sp)
        lw      ra, 8(sp)
        addi    sp, sp, 12
        bgeu    s1, s3, stop_with_error # nothing could be freed
make_cell_now:
        sw      a0, 0(s1)
        sw      a1, 4(s1)
        mv      a0, s1
        addi    s1, s1, 8
        ret

# collect_garbage: copy every cell that can be reached to the other half of
# the heap, and use that half from now on.
collect_garbage:
        addi    sp, sp, -4
        sw      ra, 0(sp)
        # The old half is from a5 to a6. The new one is from s1 to s3.
        mv      a6, s3
        la      t0, heap_end
        beq     s3, t0, use_first_half
        la      a5, heap_start
        la      s1, heap_middle
        la      s3, heap_end
        j       copy_cells
use_first_half:
        la      a5, heap_middle
        la      s1, heap_start
        la      s3, heap_middle

copy_cells:
        mv      a7, s1                  # the first copied cell to look inside
        # First copy the cells that global names and the stack point to.
        la      t0, current_program
        lw      t0, 0(t0)
        lw      a0, GLOBALS_START(t0)
        lw      a1, GLOBALS_END(t0)
        call    update_words
        mv      a0, sp
        la      a1, stack_top
        call    update_words
        # Then look inside each copied cell. This may copy more cells, which
        # moves s1 on, so it ends when there are no more to look inside.
look_inside_next:
        beq     a7, s1, collection_done
        mv      a0, a7
        addi    a7, a7, 8
        mv      a1, a7
        call    update_words
        j       look_inside_next
collection_done:
        lw      ra, 0(sp)
        addi    sp, sp, 4
        ret

# update_words: go through the words from address a0 up to a1. Where one
# points to a cell in the old half, copy the cell, unless that has been done
# already, and make the word point to the copy.
update_words:
        beq     a0, a1, update_done
        lw      t0, 0(a0)               # the word
        andi    t1, t0, 7               # its tag
        beqz    t1, update_next         # a constant, or an address
        andi    t2, t1, 1
        bnez    t2, update_next         # an integer
        sub     t2, t0, t1              # the cell it points to
        bltu    t2, a5, update_next     # it is not in the old half
        bgeu    t2, a6, update_next
        lw      t3, 0(t2)
        lw      t4, 4(t2)               # the new address, if it has moved
        li      t5, MOVED
        beq     t3, t5, point_to_copy
        sw      t3, 0(s1)
        sw      t4, 4(s1)
        mv      t4, s1
        addi    s1, s1, 8
        sw      t5, 0(t2)               # leave the new address behind
        sw      t4, 4(t2)
point_to_copy:
        add     t4, t4, t1              # put the tag back
        sw      t4, 0(a0)
update_next:
        addi    a0, a0, 4
        j       update_words
update_done:
        ret
