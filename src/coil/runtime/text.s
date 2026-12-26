# Reading and writing characters.

        .include "primitives.inc"

# A UART has no end of file, so this character marks the end of the input. It
# is the ASCII code for "end of transmission".
        .equ    END_OF_INPUT, 4

        .data
        .balign 4
        .globl  has_written
has_written:                            # not 0 once the program has written
        .word   0
input_ended:                            # not 0 after the end of the input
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

# read_character: at the end of the input, return nil. Do so again on every
# later call, because no more characters will come.
        primitive read_character
        expect_arguments 0
        addi    sp, sp, -4
        sw      ra, 0(sp)
        lw      t0, input_ended
        bnez    t0, read_nothing
        call    receive_character
        li      t0, END_OF_INPUT
        beq     a0, t0, read_end
        slli    a0, a0, 1               # tag the character code
        addi    a0, a0, 1
        j       read_done
read_end:
        la      t0, input_ended
        li      t1, 1
        sw      t1, 0(t0)
read_nothing:
        li      a0, NIL
read_done:
        lw      ra, 0(sp)
        addi    sp, sp, 4
        ret
