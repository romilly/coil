import shutil

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.program_builder import ASSEMBLER
from coil.interpreter import Interpreter
from tests.gnu_assembler import assemble_with_gnu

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
