"""Static test of the M2 reader's divq rule: the runtime of a4-pair divides 64-bit numbers.

Run: python -B compiler/m2/development/reader_divq.py
No input, no build, no decoder run. The cases are read as in reader_movslq.py. Decoder lines marked "image" are copied from the
disassembly of an a4-pair image of the pinned compiler; the others are written for the case. Exit 0 when every case passes, 1 otherwise."""
import sys

import reader_movslq as R

CASES = [
    ("register divisor (image)", "divq", "%rbx", "  0000000140005A78: 48 F7 F3           div         rax,rbx", None),
    ("memory divisor, long displacement (image)", "divq", "304(%rbp)", "  00000001400044F3: 48 F7 B5 30 01 00  div         rax,qword ptr [rbp+0000000000000130h]", None),
    ("memory divisor, negative displacement (image)", "divq", "-104(%rbp)", "  0000000140005C8C: 48 F7 75 98        div         rax,qword ptr [rbp-68h]", None),
    ("different divisor register", "divq", "%rbx", "  0000000140005A78: 48 F7 F1           div         rax,rcx", R.OPERANDS),
    ("different displacement", "divq", "-104(%rbp)", "  0000000140005C8C: 48 F7 75 90        div         rax,qword ptr [rbp-70h]", R.OPERANDS),
    ("32-bit memory divisor", "divq", "-104(%rbp)", "  0000000140005C8C: F7 75 98           div         eax,dword ptr [rbp-68h]", R.OPERANDS),
    ("signed division", "divq", "%rbx", "  0000000140005A78: 48 F7 FB           idiv        rax,rbx", R.OPERANDS),
    ("a product", "divq", "%rbx", "  0000000140005A78: 48 F7 E3           mul         rax,rbx", R.OPERANDS),
    ("a division against a product's line", "mulq", "%rbx", "  0000000140005A78: 48 F7 F3           div         rax,rbx", R.OPERANDS),
    ("32-bit register under divq", "divq", "%ebx", "  0000000140005A78: F7 F3              div         eax,ebx", R.WIDTH),
    ("unadmitted divl", "divl", "%ebx", "  0000000140005A78: F7 F3              div         eax,ebx", R.OPCODE),
    ("unadmitted idivq", "idivq", "%rbx", "  0000000140005A78: 48 F7 FB           idiv        rax,rbx", R.OPCODE),
]

if __name__ == "__main__":
    R.CASES = CASES
    sys.exit(R.main())
