# Reading and writing characters.

        .include "primitives.inc"

        .data
        .balign 4
        .globl  has_written
has_written:                            # not 0 once the program has written
        .word   0

        .text

        primitive write_character
        expect_arguments 1
        pop_integer a0
        addi    sp, sp, -4
        sw      ra, 0(sp)
        la      t0, has_written
        li      t1, 1
        sw      t1, 0(t0)
        srai    a0, a0, 1               # remove the tag bit
        call    send_character
        li      a0, NIL
        lw      ra, 0(sp)
        addi    sp, sp, 4
        ret
