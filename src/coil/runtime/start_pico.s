# The first code to run on a Pico Plus 2 W. It sets up the board, then starts
# the program in the same way as on any other board.

        .include "pico.inc"

        .text

# start_board: this is where a program begins on the Pico.
        .globl start_board
start_board:
        call    set_up_clock
        call    connect_memory_pins
        call    reset_memory_chip
        call    map_memory_chip
        j       start

# end_reset: most of the chip is held in reset until it is needed. Release the
# parts whose bits are in a0, and wait until they are ready. Uses t0 and t1.
        .globl end_reset
end_reset:
        li      t0, RESETS + CLEAR
        sw      a0, 0(t0)
        li      t0, RESETS
wait_for_reset:
        lw      t1, RESET_DONE(t0)
        and     t1, t1, a0
        bne     t1, a0, wait_for_reset
        ret
