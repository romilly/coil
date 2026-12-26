# Global names. The compiled program has one word of memory for each.

        .include "values.inc"

        .text

# load_global: get the value of the global name at address a1.
        .globl load_global
load_global:
        lw      a0, 0(a1)
        li      t0, UNDEFINED
        beq     a0, t0, stop_with_error
        ret
