"""Makes machine code with the GNU assembler, to compare with COIL's."""

from pathlib import Path
from struct import iter_unpack
from tempfile import TemporaryDirectory

from coil.adapters.program_builder import find_labels, run_tool

GNU = "riscv64-unknown-elf-"
ASSEMBLE = [f"{GNU}as", "-march=rv32im", "-mabi=ilp32", "-mno-relax"]
LINK = [f"{GNU}ld", "-m", "elf32lriscv", "--no-relax", "--no-warn-rwx-segments"]


def assemble_with_gnu(
    assembly: str, address: int, other_names: dict[str, int] | None = None
) -> str:
    """Return the machine code in the form that COIL's assembler writes.

    The linker supplies the addresses of any names that are not in the assembly.
    """
    with TemporaryDirectory() as name:
        linked = link_with_gnu(assembly, address, other_names or {}, Path(name))
        code = Path(name) / "a.bin"
        run_tool([f"{GNU}objcopy", "-O", "binary", str(linked), str(code)])
        return "".join(f"{word:08x}\n" for (word,) in iter_unpack("<I", code.read_bytes()))


def names_shared_with_gnu(
    assembly: str, address: int, other_names: dict[str, int]
) -> dict[str, int]:
    """Return the names that some assembly shares, with their values."""
    with TemporaryDirectory() as name:
        labels = find_labels(link_with_gnu(assembly, address, other_names, Path(name)))
    return {name: value for name, value in labels.items() if name not in other_names}


def link_with_gnu(
    assembly: str, address: int, other_names: dict[str, int], folder: Path
) -> Path:
    names = [f"--defsym={name}={value}" for name, value in other_names.items()]
    source, linked = folder / "a.s", folder / "a.elf"
    source.write_text(assembly)
    run_tool([*ASSEMBLE, str(source), "-o", str(folder / "a.o")])
    script = folder / "a.ld"
    script.write_text(f"SECTIONS {{ . = {address}; .all : {{ *(.text .data) }} }}")
    run_tool([*LINK, *names, "-T", str(script), str(folder / "a.o"), "-o", str(linked)])
    return linked


def names_needed(assembly: str) -> list[str]:
    """Return the names that some assembly uses but does not define."""
    with TemporaryDirectory() as name:
        source, assembled = Path(name) / "a.s", Path(name) / "a.o"
        source.write_text(assembly)
        run_tool([*ASSEMBLE, str(source), "-o", str(assembled)])
        return run_tool([f"{GNU}nm", "-u", "-j", str(assembled)]).split()
