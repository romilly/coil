# Set up a Pico Plus 2: its clock, and its PSRAM, which is an extra memory
# chip of 8 MB. Section numbers refer to the RP2350 datasheet. The chip is an
# APS6404L, which has a datasheet of its own.

# Writing to a register's address plus one of these sets or clears only the
# bits that are 1 in the word written (section 2.1.3).
        .equ    SET, 0x2000
        .equ    CLEAR, 0x3000

        .equ    CLOCKS, 0x40010000
        .equ    SYSTEM_CLOCK_CONTROL, 0x3c
        .equ    SYSTEM_CLOCK_SELECTED, 0x44

        .equ    RESETS, 0x40020000
        .equ    RESET_DONE, 0x08
        .equ    PLL_RESET, 1 << 14
        # The pins for the memory chips, and the other pins. Each kind has
        # two parts, one to connect the pins and one for their electrics.
        .equ    MEMORY_PINS_RESET, (1 << 10) | (1 << 7)
        .equ    OTHER_PINS_RESET, (1 << 9) | (1 << 6)

        .equ    CRYSTAL, 0x40048000
        .equ    CRYSTAL_STATUS, 0x04
        .equ    CRYSTAL_STARTUP, 0x0c

        .equ    PLL, 0x40050000
        .equ    PLL_POWER, 0x04
        .equ    PLL_MULTIPLIER, 0x08
        .equ    PLL_DIVIDERS, 0x0c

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

# start_board: this is where a program begins on the Pico.
        .globl start_board
start_board:
        call    set_up_clock
        call    connect_memory_pins
        call    reset_memory_chip
        call    map_memory_chip
        j       start

# set_up_clock: run at 150 MHz, instead of the slow and inexact clock that the
# chip starts with. The PSRAM's timing depends on this (sections 8.1 to 8.6).
set_up_clock:
        # Use the slow clock while changing the fast one.
        li      t0, CLOCKS
        sw      zero, SYSTEM_CLOCK_CONTROL(t0)
wait_for_slow_clock:
        lw      t1, SYSTEM_CLOCK_SELECTED(t0)
        andi    t1, t1, 1
        beqz    t1, wait_for_slow_clock

        # Start the 12 MHz crystal, allowing it 6 ms to settle.
        li      t0, CRYSTAL
        li      t1, 282                 # in units of 256 cycles
        sw      t1, CRYSTAL_STARTUP(t0)
        li      t1, 0xfabaa0            # enable, for a crystal of 1 to 15 MHz
        sw      t1, 0(t0)
wait_for_crystal:
        lw      t1, CRYSTAL_STATUS(t0)
        bgez    t1, wait_for_crystal    # the top bit means it is stable

        # The PLL multiplies the crystal by 125, to get 1500 MHz. Then it
        # divides that by 5 and by 2.
        li      t0, RESETS + SET
        li      t1, PLL_RESET
        sw      t1, 0(t0)
        mv      t2, ra
        li      a0, PLL_RESET
        call    end_reset
        mv      ra, t2
        li      t0, PLL
        li      t1, 125
        sw      t1, PLL_MULTIPLIER(t0)
        li      t1, 0x0c                # power on all but the dividers
        sw      t1, PLL_POWER(t0)
wait_for_pll:
        lw      t1, 0(t0)
        bgez    t1, wait_for_pll        # the top bit means it is steady
        li      t1, (5 << 16) | (2 << 12)
        sw      t1, PLL_DIVIDERS(t0)
        li      t1, 0x04                # power on the dividers too
        sw      t1, PLL_POWER(t0)

        # Switch to the PLL.
        li      t0, CLOCKS
        li      t1, 1
        sw      t1, SYSTEM_CLOCK_CONTROL(t0)
wait_for_fast_clock:
        lw      t1, SYSTEM_CLOCK_SELECTED(t0)
        andi    t1, t1, 2
        beqz    t1, wait_for_fast_clock
        ret

# end_reset: most of the chip is held in reset until it is needed. Release the
# parts whose bits are in a0, and wait until they are ready. Uses t0 and t1.
end_reset:
        li      t0, RESETS + CLEAR
        sw      a0, 0(t0)
        li      t0, RESETS
wait_for_reset:
        lw      t1, RESET_DONE(t0)
        and     t1, t1, a0
        bne     t1, a0, wait_for_reset
        ret

# connect_memory_pins: connect the memory interface to the pins that the flash
# and the PSRAM share, and to pin 47, which selects the PSRAM on this board.
connect_memory_pins:
        mv      t2, ra
        li      a0, MEMORY_PINS_RESET | OTHER_PINS_RESET
        call    end_reset
        mv      ra, t2
        # The six shared pins have a function register every 8 bytes, and
        # function 0 is the memory interface. Their pads are isolated from
        # the chip until bit 8 is cleared (section 9.7).
        li      t0, MEMORY_PINS + 0x14
        li      t1, MEMORY_PADS + CLEAR + 0x04
        li      t3, 1 << 8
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
reset_memory_chip:
        mv      t2, ra
        li      t0, MEMORY_INTERFACE
        # Take direct control of the interface at 150 / 30 = 5 MHz, and select
        # the second chip whenever something is being sent.
        li      t1, (30 << 22) | (1 << 7) | 1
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
        # page of 1024 bytes.
        li      t1, (1 << 30) | (2 << 28) | (16 << 17) | (2 << 12) | (2 << 8) | 2
        sw      t1, TIMING(t0)
        # Send the 8-bit command one bit at a time, then the address and the
        # data 4 bits at a time. A read has a pause of 6 cycles before the
        # data, which is counted as 24 bits.
        li      t1, (6 << 16) | (1 << 12) | (2 << 8) | (2 << 6) | (2 << 2)
        sw      t1, READ_FORMAT(t0)
        li      t1, 0xeb
        sw      t1, READ_COMMAND(t0)
        li      t1, (1 << 12) | (2 << 8) | (2 << 2)
        sw      t1, WRITE_FORMAT(t0)
        li      t1, 0x38
        sw      t1, WRITE_COMMAND(t0)

        # Memory chips are read-only until this bit is set (section 4.4).
        li      t0, CACHE_CONTROL + SET
        li      t1, 1 << 11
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
