# The console for a Pico 2 that is connected to a debugger. The debugger puts
# the input in one buffer before the program starts, and reads the output from
# another when the program has halted.

        # The compiler's own assembly must fit in either, because the compiler
        # writes it and the assembler reads it.
        .equ    INPUT_SIZE, 192 * 1024
        .equ    OUTPUT_SIZE, 192 * 1024

        .data
        .balign 4
input_next:                             # where to read the next character
        .word   input_buffer
        .globl  output_next
output_next:                            # where to write the next character
        .word   output_buffer

        # The buffers are not part of the program file.
        .section .buffers, "aw", @nobits
        .globl  input_buffer
        .globl  input_buffer_end
        .globl  output_buffer
input_buffer:
        .space  INPUT_SIZE
input_buffer_end:
output_buffer:
        .space  OUTPUT_SIZE
output_buffer_end:

        .text

# send_character: add the character code in a0 to the output. Stop if there is
# no room for it. Uses t0 to t2.
        .globl send_character
send_character:
        la      t0, output_next
        lw      t1, 0(t0)
        la      t2, output_buffer_end
        beq     t1, t2, stop
        sb      a0, 0(t1)
        addi    t1, t1, 1
        sw      t1, 0(t0)
        ret

# receive_character: return the next character code of the input in a0. The
# input ends with a special character, so nothing reads past the end of it.
# Uses t0 and t1.
        .globl receive_character
receive_character:
        la      t0, input_next
        lw      t1, 0(t0)
        lbu     a0, 0(t1)
        addi    t1, t1, 1
        sw      t1, 0(t0)
        ret

# stop: hand control to the debugger. This does not return.
        .globl stop
stop:
        ebreak
        j       stop
