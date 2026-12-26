# Write a different number to every word of the PSRAM, then read them all back.
# The result is true if every word was right. Each number depends on its
# address, so this also finds addresses that reach the same word.

        .globl  globals_start
        .globl  globals_end
        .globl  program

        .data
globals_start:
globals_end:

        .text
program:
        li      t2, 0x9e3779b1          # a large odd number
        li      t1, 0x11800000          # the end of the PSRAM
        li      t0, 0x11000000          # the start of the PSRAM
write_next:
        mul     t3, t0, t2
        sw      t3, 0(t0)
        addi    t0, t0, 4
        bne     t0, t1, write_next

        li      a0, 0                   # false, unless every word is right
        li      t0, 0x11000000          # the start of the PSRAM
read_next:
        mul     t3, t0, t2
        lw      t4, 0(t0)
        bne     t3, t4, done
        addi    t0, t0, 4
        bne     t0, t1, read_next
        li      a0, 16                  # true
done:
        j       print_last_value
