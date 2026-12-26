# Faulty programs.

        .section .rodata
error_text:     .asciz  "error"

        .text

# stop_with_error: print the error line, then stop.
        .globl stop_with_error
stop_with_error:
        la      a1, error_text
        call    print_text
        j       stop

# print_text: print the characters from address a1, up to a zero byte.
# It keeps its place in s0, which send_character does not change.
print_text:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        mv      s0, a1
print_next_character:
        lbu     a0, 0(s0)
        beqz    a0, print_text_done
        call    send_character
        addi    s0, s0, 1
        j       print_next_character
print_text_done:
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
