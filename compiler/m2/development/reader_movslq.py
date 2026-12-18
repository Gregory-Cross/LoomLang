"""Static test of the M2 reader's movslq rule (A-1a F1).

Run: python -B compiler/m2/development/reader_movslq.py
No input, no build, no decoder run. Each case pairs one AT&T line with one Microsoft
decoder line, parses the decoder line with the M1 dump_rows, and compares the two the way
the strict reader does: instruction(), then agree() under the check
"production decoded operation and operands". Decoder lines marked NM1X are copied from
the measured NM1X twin's disassembly; the others are written for the case.
A positive case passes when the comparison agrees. A fault passes when the reader refuses
with the expected status and check. Exit 0 when every case passes, 1 otherwise."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MACHINE = HERE.parent / "machine"
sys.path[:0] = [str(MACHINE / "reader"), str(MACHINE), str(HERE.parents[1] / "m1/machine")]
import production_assembly  # noqa: E402
if Path(production_assembly.__file__).resolve() != MACHINE / "reader" / "production_assembly.py":
    raise ImportError("this test requires the M2 production assembly reader")
from assembly import dump_rows  # noqa: E402
from image import GateError, agree  # noqa: E402

BASE = 0x140000000
CHECK = "production decoded operation and operands"
OPERANDS = ("MISMATCH", CHECK)
WIDTH = ("INCOMPLETE", "source register width")
OPCODE = ("INCOMPLETE", "unsupported production opcode")

# (name, AT&T opcode, AT&T operands, decoder line, None for a match or (status, check))
CASES = [
    # Positive controls: register and memory sources.
    ("register source (NM1X m1_runtime line 1252)", "movslq", "%eax, %rcx",
     "  00000001400039B5: 48 63 C8           movsxd      rcx,eax", None),
    ("extended register source", "movslq", "%r8d, %rdi",
     "  000000014000D9C4: 49 63 F8           movsxd      rdi,r8d", None),
    ("memory source, base and displacement", "movslq", "60(%rax), %rdx",
     "  000000014000121F: 48 63 50 3C        movsxd      rdx,dword ptr [rax+3Ch]", None),
    ("memory source, base, index and scale", "movslq", "-8(%rbp,%rcx,4), %rax",
     "  0000000140001000: 48 63 44 8D F8     movsxd      rax,dword ptr [rbp+rcx*4-8]", None),
    # Faults the rule refuses.
    ("different destination register", "movslq", "%eax, %rcx",
     "  00000001400039B5: 48 63 D0           movsxd      rdx,eax", OPERANDS),
    ("different source register", "movslq", "%eax, %rcx",
     "  00000001400039B5: 48 63 CA           movsxd      rcx,edx", OPERANDS),
    ("16-bit register source", "movslq", "%ax, %rcx",
     "  00000001400039B5: 48 0F BF C8        movsx       rcx,ax", WIDTH),
    ("16-bit memory source", "movslq", "60(%rax), %rdx",
     "  000000014000121F: 48 0F BF 50 3C     movsx       rdx,word ptr [rax+3Ch]", OPERANDS),
    ("16-bit memory width under movsxd", "movslq", "60(%rax), %rdx",
     "  000000014000121F: 48 63 50 3C        movsxd      rdx,word ptr [rax+3Ch]", OPERANDS),
    ("64-bit register source", "movslq", "%rax, %rcx",
     "  00000001400039B5: 48 8B C8           mov         rcx,rax", WIDTH),
    ("32-bit destination register", "movslq", "%eax, %ecx",
     "  00000001400039B5: 8B C8              mov         ecx,eax", WIDTH),
    ("zero-extending register form", "movslq", "%eax, %rcx",
     "  00000001400039B5: 8B C8              mov         ecx,eax", OPERANDS),
    ("zero-extending memory form", "movslq", "60(%rax), %rdx",
     "  000000014000121F: 8B 50 3C           mov         edx,dword ptr [rax+3Ch]", OPERANDS),
    ("zero-extending byte form", "movslq", "%eax, %rcx",
     "  00000001400039B5: 48 0F B6 C8        movzx       rcx,al", OPERANDS),
    # The alias admits exactly one spelling and one decoded operation.
    ("movsxd against a 32-bit move line", "movl", "%eax, %ecx",
     "  00000001400039B5: 48 63 C8           movsxd      rcx,eax", OPERANDS),
    ("movsxd against a cltq line", "cltq", "",
     "  00000001400039B5: 48 63 C0           movsxd      rax,eax", OPERANDS),
    ("unadmitted movswq", "movswq", "%ax, %rcx",
     "  00000001400039B5: 48 0F BF C8        movsx       rcx,ax", OPCODE),
    ("unadmitted movsbq", "movsbq", "%al, %rcx",
     "  00000001400039B5: 48 0F BE C8        movsx       rcx,al", OPCODE),
    ("unadmitted movsxd spelling", "movsxd", "%eax, %rcx",
     "  00000001400039B5: 48 63 C8           movsxd      rcx,eax", OPCODE),
]


def run_case(op, arg, line):
    rows = dump_rows((line + "\r\n").encode("ascii"), BASE)
    [ins] = rows.values()
    expected, actual = production_assembly.instruction(op, arg, ins, {})
    agree(actual, expected, CHECK)
    return actual


def main():
    failed = 0
    for name, op, arg, line, want in CASES:
        try:
            actual = run_case(op, arg, line)
            got = None
        except GateError as error:
            actual = None
            got = (error.record["status"], error.record["check"])
        ok = got == want
        failed += not ok
        print(json.dumps({"case": name, "line": op + " " + arg, "decoded": line.split(": ", 1)[1],
                          "expected": want, "observed": got, "decoded_operation": actual,
                          "result": "pass" if ok else "FAIL"}))
    print(json.dumps({"cases": len(CASES), "failed": failed}))
    return 1 if failed or not CASES else 0


if __name__ == "__main__":
    sys.exit(main())
