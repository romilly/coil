# The Pico Plus 2 W's PSRAM, which is an extra memory chip of 8 MB. It is an
# APS6404L, which has a datasheet of its own.

        .include "pico.inc"

        # The pins for the memory chips, and the other pins. Each kind has
        # two parts, one to connect the pins and one for their electrics.
        .equ    MEMORY_PINS_RESET, 0x480        # bits 10 and 7
        .equ    OTHER_PINS_RESET, 0x240         # bits 9 and 6

        .equ    PINS, 0x40028000
        .equ    PIN_47_FUNCTION, 0x17c
        .equ    PADS, 0x40038000
        .equ    PAD_47, 0xc0
        .equ    MEMORY_PINS, 0x40030000
        .equ    MEMORY_PADS, 0x40040000

        .equ    MEMORY_INTERFACE, 0x400d0000
        .equ    DIRECT_CONTROL, 0x00
        .equ    DIRECT_SEND, 0x04
        .equ    TIMING, 0x20
        .equ    READ_FORMAT, 0x24
        .equ    READ_COMMAND, 0x28
        .equ    WRITE_FORMAT, 0x2c
        .equ    WRITE_COMMAND, 0x30

        .equ    CACHE_CONTROL, 0x400c8000
        .equ    CACHE_MAINTENANCE, 0x18000000
        .equ    CACHE_SIZE, 16384

        .text

# connect_memory_pins: connect the memory interface to the pins that the flash
# and the PSRAM share, and to pin 47, which selects the PSRAM on this board.
        .globl connect_memory_pins
connect_memory_pins:
        mv      t2, ra
        li      a0, MEMORY_PINS_RESET + OTHER_PINS_RESET
        call    end_reset
        mv      ra, t2
        # The six shared pins have a function register every 8 bytes, and
        # function 0 is the memory interface. Their pads are isolated from
        # the chip until bit 8 is cleared (section 9.7).
        li      t0, MEMORY_PINS + 0x14
        li      t1, MEMORY_PADS + CLEAR + 0x04
        li      t3, 0x100               # bit 8
        li      t4, 6
connect_next_pin:
        sw      zero, 0(t0)
        sw      t3, 0(t1)
        addi    t0, t0, 8
        addi    t1, t1, 4
        addi    t4, t4, -1
        bnez    t4, connect_next_pin
        # Pin 47: function 9 is the select line of the second memory chip.
        # The line is active when low, so pull it up.
        li      t0, PINS
        li      t1, 9
        sw      t1, PIN_47_FUNCTION(t0)
        li      t0, PADS
        li      t1, 0x5a
        sw      t1, PAD_47(t0)
        ret

# reset_memory_chip: put the PSRAM into its normal state, in which commands
# are sent one bit at a time. It does not reset with the RP2350, so an earlier
# program may have left it expecting four bits at a time (section 12.14.5).
        .globl reset_memory_chip
reset_memory_chip:
        mv      t2, ra
        li      t0, MEMORY_INTERFACE
        # Take direct control of the interface at 150 / 30 = 5 MHz, and select
        # the second chip whenever something is being sent.
        #   bits 22 to 29     30    divide the clock by this
        #   bit 7             1     select the second chip
        #   bit 0             1     take direct control
        li      t1, 0x7800081
        sw      t1, DIRECT_CONTROL(t0)
        call    wait_until_sent
        li      a0, 0x1a00f5            # leave four-bit mode, sent as 4 bits
        call    send_command
        li      a0, 0x100066            # enable reset
        call    send_command
        li      a0, 0x100099            # reset
        call    send_command
        sw      zero, DIRECT_CONTROL(t0)
        jr      t2

# send_command: send the word in a0, whose low 8 bits are the command. The
# other bits say how to send it, and to ignore the reply. Uses t1.
send_command:
        sw      a0, DIRECT_SEND(t0)
wait_until_sent:
        lw      t1, DIRECT_CONTROL(t0)
        andi    t1, t1, 2               # busy
        bnez    t1, wait_until_sent
        ret

# map_memory_chip: make the PSRAM appear as memory, from address 0x11000000.
        .globl map_memory_chip
map_memory_chip:
        li      t0, MEMORY_INTERFACE
        # The chip's limits, and the settings that keep to them, counted in
        # cycles of 6.67 ns:
        #   at most 84 MHz                     divide the clock by 2
        #   selected for at most 8 us          16 x 64 cycles, or 6.8 us,
        #                                      plus the end of a transfer
        #   not selected for at least 18 ns    2 cycles, and 1 is added
        #   data arrives up to 5.5 ns late     sample it 2 half cycles late
        # Join transfers that follow on from each other, but not across a
        # page of 1024 bytes. So the fields are:
        #   bits 30 and 31    1     join transfers
        #   bits 28 and 29    2     the size of a page
        #   bits 17 to 22     16    the longest time selected
        #   bits 12 to 16     2     the shortest time not selected
        #   bits 8 to 10      2     how late to sample the data
        #   bits 0 to 7       2     divide the clock by this
        li      t1, 0x60202202
        sw      t1, TIMING(t0)
        # Send the 8-bit command one bit at a time, then the address and the
        # data 4 bits at a time. A read has a pause of 6 cycles before the
        # data, which is counted as 24 bits.
        #   bits 16 to 18     6     the pause, in units of 4 bits
        #   bit 12            1     there is an 8-bit command
        #   bits 8 and 9      2     send the data 4 bits at a time
        #   bits 6 and 7      2     and the pause
        #   bits 2 and 3      2     and the address
        li      t1, 0x61288
        sw      t1, READ_FORMAT(t0)
        li      t1, 0xeb
        sw      t1, READ_COMMAND(t0)
        li      t1, 0x1208              # the same, but without the pause
        sw      t1, WRITE_FORMAT(t0)
        li      t1, 0x38
        sw      t1, WRITE_COMMAND(t0)

        # Memory chips are read-only until this bit is set (section 4.4).
        li      t0, CACHE_CONTROL + SET
        li      t1, 0x800               # bit 11
        sw      t1, 0(t0)

        # The processor reaches the chip through a cache. Mark each of its
        # lines, of 8 bytes, as empty. The address says what to do.
        li      t0, CACHE_MAINTENANCE
        li      t1, CACHE_MAINTENANCE + CACHE_SIZE
empty_next_line:
        sw      zero, 0(t0)
        addi    t0, t0, 8
        bne     t0, t1, empty_next_line
        fence
        ret
