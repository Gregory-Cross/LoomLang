"""The C texts of the branches dot/0246, dot/0247 and dot/0248, compiled and compared with Python. Run: python3 -B outside_proposals.py FOLDER

The texts are taken from the branches with git show, so fetch these first. Only values and lengths are compared, no digit reads and no records.
"""
import ctypes
from pathlib import Path
import subprocess
import sys

import compare_with_python as compare

TEXTS = {"mul": ("dot/0246-multiplication-in-c-with-its-proof", "mul_annotated.c.txt"), "div": ("dot/0247-division-in-c-with-its-proof", "divmod_u32.c.txt"),
         "bits": ("dot/0248-shifts-and-bitwise-in-c", "shift_bitwise.c.txt")}
folder = Path(sys.argv[1]) / "outside"
folder.mkdir(parents=True, exist_ok=True)
git = lambda *a: subprocess.run(["git", *a], cwd=Path(__file__).parent, capture_output=True, text=True, check=True).stdout
size, u32 = ctypes.c_size_t, ctypes.c_uint32
lib = {}
for name, (branch, file) in TEXTS.items():
    path = next(p for p in git("ls-tree", "-r", "--full-tree", "--name-only", "origin/" + branch).splitlines() if p.endswith("/" + file))
    (folder / (name + ".c")).write_text(git("show", "origin/%s:%s" % (branch, path)))
    for compiler in ("clang", "gcc"):
        subprocess.run([compiler, "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC", folder / (name + ".c"), "-o", folder / (name + ".so")], check=True)
    lib[name] = ctypes.CDLL(str(folder / (name + ".so")))


def words(v): return max(1, (v.bit_length() + 31) // 32)
def array(v, n=None): return (u32 * (n or words(v)))(*(v >> 32 * i & 0xffffffff for i in range(n or words(v))))
def number(z, n): return sum(z[i] << 32 * i for i in range(n))


class Nat(ctypes.Structure): _fields_ = [("count", size), ("limbs", ctypes.POINTER(u32))]
class Plan(ctypes.Structure): _fields_ = [("c", size), ("d", size), ("zero", ctypes.c_bool)]


def nat(v):
    a = array(v)
    return Nat(len(a), a), a


mul, div, sb = lib["mul"].dot_mul_words, lib["div"].dot_divmod_u32, lib["bits"]
mul.restype = div.restype = sb.sb_size_left.restype = sb.sb_size_right.restype = sb.sb_left.restype = sb.sb_right.restype = ctypes.c_bool
for f in ("and", "or", "xor"):
    getattr(sb, "sb_size_" + f).restype = size
    getattr(sb, "sb_" + f).restype = ctypes.c_bool
count = dict(mul=0, divmod=0, bits=0, shifts=0)
bits, n = compare.bits, size()
for family, them in compare.pairs(True).items():
    for x, y in them:
        X, Y, nx, ny = array(x), array(y), words(x), words(y)
        z = (u32 * (nx + ny))()
        assert mul(z, size(nx + ny), ctypes.byref(n), X, size(nx), Y, size(ny)) and n.value == words(x * y) and number(z, n.value) == x * y, (x, y)
        count["mul"] += 1
        if y:
            k, m = max(1, nx - ny + 1), size()
            q, r, u, d = (u32 * k)(), (u32 * ny)(), (u32 * (nx + 1))(), (u32 * ny)()
            assert div(X, size(nx), Y, size(ny), q, size(k), ctypes.byref(n), r, size(ny), ctypes.byref(m), u, size(nx + 1), d, size(ny))
            assert (number(q, n.value), number(r, m.value), n.value, m.value) == (*divmod(x, y), words(x // y), words(x % y)), (x, y)
            count["divmod"] += 1
        (a, _a), (b, _b) = nat(x), nat(y)
        for op, v in (("and", x & y), ("or", x | y), ("xor", x ^ y)):
            c = getattr(sb, "sb_size_" + op)(ctypes.byref(a), size(bits(x)), ctypes.byref(b), size(bits(y)))
            out, _o = nat(1 << c - 1)
            assert c == bits(v) and getattr(sb, "sb_" + op)(ctypes.byref(out), ctypes.byref(a), ctypes.byref(b), size(c)) and number(out.limbs, out.count) == v, (op, x, y)
            count["bits"] += 1
import random
for x, k in compare.amounts(True, random.Random(7)):
    if k > 10 ** 6:
        continue
    (a, _a), (b, _b), p = nat(x), nat(k), Plan()
    assert sb.sb_size_left(ctypes.byref(a), size(bits(x)), ctypes.byref(b), size(bits(k)), ctypes.byref(p)) and p.c == bits(x << k)
    out, _o = nat(1 << p.c - 1)
    assert sb.sb_left(ctypes.byref(out), ctypes.byref(a), ctypes.byref(p)) and number(out.limbs, out.count) == x << k, (x, k)
    assert sb.sb_size_right(size(bits(x)), ctypes.byref(b), size(bits(k)), ctypes.byref(p)) and p.c == bits(x >> k)
    out, _o = nat(1 << p.c - 1)
    assert sb.sb_right(ctypes.byref(out), ctypes.byref(a), ctypes.byref(p)) and number(out.limbs, out.count) == x >> k, (x, k)
    count["shifts"] += 2
print("the outside texts compile without a warning and agree with Python:", count)
