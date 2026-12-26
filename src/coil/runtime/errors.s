# Faulty programs.

        .data
        .balign 4
error_text:                             # the character codes of "error", then 0
        .word   101
        .word   114
        .word   114
        .word   111
        .word   114
        .word   0

        .text

# stop_with_error: print the error line, then stop. It keeps its place in s0,
# which send_character does not change.
        .globl stop_with_error
stop_with_error:
        la      s0, error_text
print_next_character:
        lw      a0, 0(s0)
        beqz    a0, stop
        call    send_character
        addi    s0, s0, 4
        j       print_next_character
