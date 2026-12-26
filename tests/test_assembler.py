import shutil
from collections.abc import Callable

import pytest
from hamcrest import assert_that, contains_string, empty, equal_to, not_

from coil.adapters.pico_runner import BOARD_FILES as PICO_FILES
from coil.adapters.pico_runner import RUNTIME_ADDRESS
from coil.adapters.program_builder import (
    ASSEMBLER,
    COMPILER,
    HEADER,
    compile_to_assembly,
    runtime_with_printer,
)
from coil.adapters.qemu_runner import BOARD_FILES as QEMU_FILES
from coil.adapters.qemu_runner import QemuRunner
from coil.interpreter import Interpreter
from tests.gnu_assembler import (
    assemble_with_gnu,
    names_needed,
    names_shared_with_gnu,
)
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
        # These need 32 bits, which is one more than a COIL integer has.
        "li a0,0x40000000",
        "li a0,0x7ffff800",
        "li a0,0x80000000",
        "li a0,0xffffffff",
        "li t6,0xdeadbeef",
        "li a0,-2147483648",
        ".word 0xffffffff",
        # The upper 20 bits are enough for this one.
        "li a0,4096",
        "add a0,a1,a2",
        "sub t6,zero,t6",
        "neg a0,a7",
        "and a0,a1,t1",
        "or s1,s11,t2",
        "sll a0,a0,a1",
        "sra a0,a0,t6",
        "mul t3,t0,t2",
        "div a0,a0,t0",
        "rem t1,a0,t0",
        "slli a0,a0,0",
        "slli a0,a1,31",
        "srai a0,a0,1",
        "srai t6,s11,31",
        "lbu a0,-2048(s0)",
        "lbu t6,2047(t6)",
        "sb a0,-2048(t1)",
        "sb t6,2047(a0)",
        "jr t0",
        "ebreak",
        "fence",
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
        "program:\n.word program\n",
        "L1:\nbeq a0,t6,L1\nbne t6,a0,L1\nbnez s3,L1\n",
        "blt a0,a1,L1\nbltu s1,s3,L1\nbgeu a2,a3,L1\nL1:\n",
        "bgez a0,L1\nbleu a0,t1,L1\nL1:\n",
        # Constants and sums
        ".equ TAG,2\nli a0,TAG\naddi t6,t6,TAG\nlw a0,TAG(a1)\n.word TAG\n",
        ".equ FIRST,0 - 2\n.equ REST,FIRST + 4\nlw a0,FIRST(a0)\nsw a1,REST(a0)\n",
        ".equ PADS, 0x40038000\nli t1, PADS + 0x3000 + 4\nli t2, PADS - 0x8000\n",
        ".equ BIG,0xc0000000\nli t1,BIG + BIG\nli t2,1 - BIG\n",
        "cell:\n.word 32\n.equ value,cell + 6\n.word value\nla a0,value\n",
        ".equ SIZE,5000\nli a0,SIZE\nj L1\nL1:\n",
        # The layout of a file that a person wrote
        "# A comment: it ends with a colon:\n\nL1:    # here\n    li   a0, 1  # a, b\n    j    L1\n",
        '"global:a:#b":\nla a0,"global:a:#b"  # not a comment before this\n',
        ".word 1\n.balign 8\n.word 2\n.balign 8\n.word 3\n.word 4\n.balign 8\nL1:\nj L1\nret\n",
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
        "slli a0,a0,32\n",
        "srai a0,a0,-1\n",
        "li a0,0x100000000\n",
        "li a0,12z\n",
        "add a0,a1\n",
        # The size of the code would depend on something that is not known yet.
        "li a0,LATER\n.equ LATER,5\n",
        "j nowhere\n",
        ".global nowhere\n",
        f".equ far,{ADDRESS + 4096}\nbeqz t0,far\n",
        f".equ far,{ADDRESS + 2**20}\nj far\n",
    ],
)
def test_mistake_is_an_error(assembly: str) -> None:
    assert_that(assemble(assembly), equal_to("error"))


@pytest.mark.parametrize(
    ("assembly", "names"),
    [
        (".global L1\nret\nL1:\nret\n", f".equ L1,{ADDRESS + 4:#010x}\n"),
        ("ret\nL1:\n.global L1\n", f".equ L1,{ADDRESS + 4:#010x}\n"),
        (".equ SIZE,5\n.global SIZE\nret\n", ".equ SIZE,0x00000005\n"),
        (".equ BIG,0xdeadbeef\n.global BIG\nret\n", ".equ BIG,0xdeadbeef\n"),
        (
            ".global second_one\n.global first_one\nfirst_one:\nsecond_one:\nret\n",
            f".equ second_one,{ADDRESS:#010x}\n.equ first_one,{ADDRESS:#010x}\n",
        ),
    ],
)
def test_shared_names_follow_the_machine_code(assembly: str, names: str) -> None:
    code = assemble_with_gnu(assembly, ADDRESS)
    assert_that(assemble(assembly), equal_to(code + names))


def test_later_program_can_use_the_shared_names() -> None:
    output = assemble(".global stop\nret\nstop:\nj stop\n")
    names = output[output.index(".equ") :]
    expected = assemble_with_gnu("call stop\n", ADDRESS, {"stop": ADDRESS + 4})
    assert_that(assemble(f"{names}call stop\n"), equal_to(expected))


READABLE = "\n".join(source for source in PROGRAMS if source not in UNREADABLE)


@pytest.fixture(scope="module")
def compiled_assembler() -> Callable[[str], str]:
    """The assembler, compiled and run under QEMU, which suits large programs."""
    runner = QemuRunner()
    program = compile_to_assembly(ASSEMBLER.read_text())
    return lambda input_text: runner.run_assembly(program, input_text)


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
    check_whole_program(HEADER + compile_to_assembly(source), compiled_assembler)


@pytest.mark.skipif(
    shutil.which("qemu-system-riscv32") is None, reason="QEMU is not installed"
)
@pytest.mark.parametrize(
    ("board_files", "address"),
    # QEMU's real address does not fit in a COIL integer, so use another.
    [(QEMU_FILES, ADDRESS), (PICO_FILES, RUNTIME_ADDRESS)],
    ids=["qemu", "pico"],
)
def test_whole_runtime_has_the_right_code(
    board_files: list[str], address: int, compiled_assembler: Callable[[str], str]
) -> None:
    # The GNU assembler rounds the size of each section up to a multiple of 8.
    # So use a single section, and round its size up for COIL too.
    source = runtime_with_printer(board_files).replace("\n.data\n", "\n") + ".balign 8\n"
    assert_that(source, not_(contains_string(".data")))
    check_whole_program(source, compiled_assembler, address)


def test_pico_runtime_has_its_own_memory_layout() -> None:
    # Nothing is left to the linker, because COIL does not have one.
    assert_that(names_needed(runtime_with_printer(PICO_FILES)), empty())


def check_whole_program(
    program: str, compiled_assembler: Callable[[str], str], address: int = ADDRESS
) -> None:
    # Any addresses will do for the other names, as long as jumps can reach them.
    others = {
        name: address - 4096 + 4 * position
        for position, name in enumerate(names_needed(program))
    }
    definitions = "".join(f".equ {name},{value}\n" for name, value in others.items())
    shared = names_shared_with_gnu(program, address, others)
    # Comparing lines makes a difference easier to find in the test's report.
    expected = assemble_with_gnu(program, address, others).splitlines()
    lines = compiled_assembler(f"{address}\n{definitions}{program}").splitlines()
    assert lines[: len(expected)] == expected
    names = [f".equ {name},{value:#010x}" for name, value in shared.items()]
    assert sorted(lines[len(expected) :]) == sorted(names)
