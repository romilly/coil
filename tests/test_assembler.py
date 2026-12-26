import shutil
from collections.abc import Callable

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.program_builder import ASSEMBLER, COMPILER, compile_to_assembly
from coil.adapters.qemu_runner import QemuRunner
from coil.interpreter import Interpreter
from tests.gnu_assembler import assemble_with_gnu, names_needed
from tests.shared_programs import PROGRAMS, UNREADABLE

pytestmark = pytest.mark.skipif(
    shutil.which("riscv64-unknown-elf-as") is None,
    reason="The GNU assembler for RISC-V is not installed",
)

ADDRESS = 0x20010000


def assemble(assembly: str) -> str:
    return Interpreter().run(ASSEMBLER.read_text(), f"{ADDRESS}\n{assembly}")


@pytest.mark.parametrize(
    "instruction",
    [
        "addi sp,sp,-2048",
        "addi t0,a1,2047",
        "andi t0,a0,-9",
        "mv s0,sp",
        "mv sp,s0",
        "lw a0,4(sp)",
        "lw ra,-2048(s0)",
        "sw s0,2047(sp)",
        "sw a0,-4(s1)",
        "sw ra,0(t6)",
        "ret",
        ".word 536870912",
        ".word 32",
        "li a0,0",
        "li a7,-2048",
        "li a0,2047",
        # The compiler writes the word for a COIL integer in this form. If it
        # does not fit in 12 bits, it takes two instructions.
        "li a0,0*2+1",
        "li a0,1023*2+1",
        "li a0,1024*2+1",
        "li a0,2047*2+1",
        "li a0,-1024*2+1",
        "li a0,-1025*2+1",
        "li a0,1000000*2+1",
        "li a0,1073741823*2+1",
        "li a0,-1073741824*2+1",
    ],
)
def test_instruction_has_the_right_code(instruction: str) -> None:
    line = f"{instruction}\n"
    assert_that(assemble(line), equal_to(assemble_with_gnu(line, ADDRESS)))


FILLER = "ret\n" * 1000


@pytest.mark.parametrize(
    "assembly",
    [
        "L1:\nj L1\n",
        "j L1\nret\nL1:\n",
        "ret\nL1:\nret\nbeqz t0,L1\n",
        "beqz a0,L1\nret\nL1:\nret\n",
        f"L1:\n{FILLER}beqz t0,L1\nj L1\n",
        f"beqz t0,L1\nj L1\n{FILLER}L1:\n",
        # These are the furthest that a branch and a jump can reach.
        "beqz t0,L1\n" + "ret\n" * 1022 + "L1:\n",
        "L1:\n" + "ret\n" * 1024 + "beqz t0,L1\n",
        f".equ far,{ADDRESS + 2**20 - 2}\nj far\n",
        f".equ far,{ADDRESS - 2**20}\nj far\n",
        "ret\nprogram:\nret\ncall program\n",
        "call program\nret\nprogram:\n",
        # The lower 12 bits of the distance are signed, so try both sides of 2048.
        f".equ far,{ADDRESS + 2047}\ncall far\n",
        f".equ far,{ADDRESS + 2048}\ncall far\n",
        ".equ stop,268435456\ncall stop\n",
        '.data\n.balign 4\n"global:x":\n.word 32\n',
        'la a1,"global:empty?"\nret\n.data\n"global:empty?":\n.word 32\n',
        '"global:->x,(y)*":\nla a0,"global:->x,(y)*"\n',
        ".equ add_value,536871174\n.word add_value\n",
        ".globl program\nprogram:\n.word program\n",
        # Later labels depend on the size of everything before them.
        "li a0,5*2+1\nli a0,5000*2+1\ncall L1\nla a0,L1\nL1:\nj L1\n",
    ],
)
def test_reference_has_the_right_code(assembly: str) -> None:
    assert_that(assemble(assembly), equal_to(assemble_with_gnu(assembly, ADDRESS)))


@pytest.mark.parametrize(
    "assembly",
    [
        "xor a0,a0,a0\n",
        "addi a0,a0,2048\n",
        "sw a0,-2049(sp)\n",
        "mv a0,q9\n",
        "j nowhere\n",
        f".equ far,{ADDRESS + 4096}\nbeqz t0,far\n",
        f".equ far,{ADDRESS + 2**20}\nj far\n",
    ],
)
def test_mistake_is_an_error(assembly: str) -> None:
    assert_that(assemble(assembly), equal_to("error"))


# A program begins with the addresses that the runtime needs to know.
HEADER = ".word program\n.word globals_start\n.word globals_end\n"

READABLE = "\n".join(source for source in PROGRAMS if source not in UNREADABLE)


@pytest.fixture(scope="module")
def compiled_assembler() -> Callable[[str], str]:
    """The assembler, compiled and run under QEMU, which suits large programs."""
    runner = QemuRunner()
    program = compile_to_assembly(ASSEMBLER.read_text())
    return lambda assembly: runner.run_assembly(program, f"{ADDRESS}\n{assembly}")


@pytest.mark.skipif(
    shutil.which("qemu-system-riscv32") is None, reason="QEMU is not installed"
)
@pytest.mark.parametrize(
    "source",
    [COMPILER.read_text(), ASSEMBLER.read_text(), READABLE],
    ids=["compiler", "assembler", "shared-programs"],
)
def test_whole_program_has_the_right_code(
    source: str, compiled_assembler: Callable[[str], str]
) -> None:
    program = HEADER + compile_to_assembly(source)
    # Any addresses will do for the runtime, as long as jumps can reach them.
    runtime = "".join(
        f".equ {name},{ADDRESS - 4096 + 4 * position}\n"
        for position, name in enumerate(names_needed(program))
    )
    assembly = runtime + program
    # Comparing lines makes a difference easier to find in the test's report.
    expected = assemble_with_gnu(assembly, ADDRESS).splitlines()
    assert compiled_assembler(assembly).splitlines() == expected
