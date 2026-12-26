# Run COIL on a Pico Plus 2 W

This guide connects a Pimoroni Pico Plus 2 W to your computer through a debug probe, and runs a COIL program on it. You need no soldering, and the board's flash is not changed.

## What you need

- A Pico Plus 2 W. COIL uses its 8 MB of PSRAM, which a Raspberry Pi Pico 2 does not have. The Pico Plus 2 without wireless should also work, but has not been tried.
- A Raspberry Pi Debug Probe, or a spare Pico or Pico W with header pins to act as one. COIL has been tried only with a Pico W.
- A 3-pin JST-SH debug cable. For a spare Pico, the other end must have loose pins.
- COIL and the RISC-V tools: see [Installation](installation.md).

## 1. Prepare the probe

Skip this step if you have a Raspberry Pi Debug Probe.

Hold down the BOOTSEL button of the spare Pico while you plug it in. Then copy `debugprobe_on_pico.uf2` onto it, from the [debugprobe releases](https://github.com/raspberrypi/debugprobe/releases/latest). This replaces the program that is on it.

## 2. Connect the boards

Unplug both boards, then connect them. The colours are those of Raspberry Pi's cables.

| Spare Pico | Pico Plus 2 W debug connector | Colour |
|---|---|---|
| GP2 (pin 4) | SWCLK | orange |
| GND (pin 3) | GND | black |
| GP3 (pin 5) | SWDIO | yellow |

## 3. Install openocd

`openocd` is the program that controls the probe. The version in Ubuntu does not support the board's RISC-V cores, so use the one that Raspberry Pi publishes.

1. Download it from the [pico-sdk-tools releases](https://github.com/raspberrypi/pico-sdk-tools/releases/latest).
2. Unpack it into `~/tools/openocd`, which is where COIL looks for it.
3. Install the library that it needs:

   ```bash
   sudo apt install libhidapi-hidraw0
   ```

4. Check that it starts. This should print a version number:

   ```bash
   ~/tools/openocd/openocd --version
   ```

## 4. Allow yourself to use the probe

On Linux, this lets you use the probe without `sudo`. You must be in the `plugdev` group.

```bash
echo 'SUBSYSTEM=="usb", ATTRS{idVendor}=="2e8a", MODE="0660", GROUP="plugdev"' | sudo tee /etc/udev/rules.d/60-raspberry-pi.rules
sudo udevadm control --reload
```

## 5. Run a program

Plug both boards into the computer. Then, in Python:

```python
from contextlib import closing

from coil.adapters.pico_runner import PicoRunner

with closing(PicoRunner()) as pico:
    print(pico.run("(defn square [n] (* n n)) (square 7)"))
```

```text
49
```

`closing` disconnects from the probe at the end. Only one program can use the probe at a time.

Afterwards, press RESET on the Pico Plus 2 W to go back to the program in its flash.

## If it does not work

| Message | What to do |
|---|---|
| `error while loading shared libraries: libhidapi-hidraw.so.0` | Install the library, as in step 3. |
| `No such file or directory`, naming `openocd` | Check that the program is at `~/tools/openocd/openocd`. |

## Next

[Build a program on the Pico](build-on-the-pico.md), using the compiler and assembler that run on the board itself.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
