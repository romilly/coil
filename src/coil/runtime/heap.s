# The heap, where cells of two words are handed out in order. Register s1
# always holds the address of the next free cell.

        .text

# make_cell: make a cell from the words in a0 and a1, and return its address
# in a0. Uses t0.
        .globl make_cell
make_cell:
        la      t0, heap_end
        bgeu    s1, t0, stop_with_error # there are no cells left
        sw      a0, 0(s1)
        sw      a1, 4(s1)
        mv      a0, s1
        addi    s1, s1, 8
        ret
