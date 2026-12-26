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
