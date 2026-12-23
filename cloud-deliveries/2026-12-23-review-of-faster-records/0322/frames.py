"""Own reading of stack use from machine code, and the compile step. frames.compile(...) -> (.su numbers, own numbers, notes)."""
import re, subprocess, bisect
from pathlib import Path
BASE = ("-std=c11", "-O0", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror")  # c_forms.FLAGS
PLAIN = ("-fno-stack-protector", "-fcf-protection=none", "-fno-stack-clash-protection")  # what Ubuntu's gcc switches on by itself, off again
def o(level): return tuple(level if f == "-O0" else f for f in BASE)
WIN = "x86_64-w64-mingw32-gcc"
CONFIGS = {"gcc-13 as shipped": ("gcc-13", BASE), "gcc-13 plain": ("gcc-13", BASE + PLAIN), "gcc-14 plain": ("gcc-14", BASE + PLAIN), "gcc-14 as shipped": ("gcc-14", BASE),
  "gcc-12 plain": ("gcc-12", BASE + PLAIN), "gcc-11 plain": ("gcc-11", BASE + PLAIN), "clang-18": ("clang", BASE), "mingw gcc-13": (WIN, BASE),
  "gcc-13 -O1 plain": ("gcc-13", o("-O1") + PLAIN), "gcc-13 -O2 plain": ("gcc-13", o("-O2") + PLAIN), "clang-18 -O2": ("clang", o("-O2")), "mingw -O2": (WIN, o("-O2")),
  "gcc-13 protector-strong": ("gcc-13", BASE + PLAIN[1:] + ("-fstack-protector-strong",)), "gcc-13 cf off only": ("gcc-13", BASE + ("-fcf-protection=none",)),
  "gcc-13 no-omit-fp": ("gcc-13", BASE + PLAIN + ("-fno-omit-frame-pointer",)), "gcc-13 omit-fp": ("gcc-13", BASE + PLAIN + ("-fomit-frame-pointer",)),
  "gcc-13 -O2 omit-fp clash": ("gcc-13", o("-O2") + ("-fomit-frame-pointer", "-fstack-clash-protection"))}
GEN = re.compile(r"(root|definition_\d+)(\..*)?"); SU = re.compile(r"[^\t]*:(\w[\w.]*)\t(\d+)\t([\w,]+)")
INSN = re.compile(r"\s*([0-9a-f]+):\t([a-z0-9]+(?: [a-z0-9]+)*?)(?:\s+([^#\n]*?))?\s*(?:#.*)?(?:<[^>]*>)?\s*$")
NUM = lambda s: int(s, 16) if s else 0
def signed(s): return -int(s[1:], 16) if s.startswith("-") else int(s or "0", 16)
def walk(insns, at, start, end, starts=()):
    """Largest stack use from the entry at `start`, the return address counted. Follows every jump. insns: [(address, mnemonic, operands)], `at`: their addresses.
    Returns (settled depth at calls, deepest, notes, how many depths at calls, {callee's address: depth}). A state is (depth, depth of rbp or None, depth in r11, constant in rax)."""
    seen, todo, deep, calls, notes, table, to = {}, [(start, (8, None, None, None))], 8, set(), set(), None, {}
    while todo or table:
        if not todo:  # targets of a jump table: code of this function after a jump or return that nothing else reaches, with the depth of the table's jump
            i = next((i for i in range(bisect.bisect_left(at, start), bisect.bisect_left(at, end)) if at[i] not in seen and not insns[i][1].startswith("nop") and insns[i][1] != "xchg"), None)
            if i is None: break
            todo.append((at[i], table))
        pc, st = todo.pop(); i = bisect.bisect_left(at, pc)
        while True:
            if i >= len(at): notes.add("ran off the text"); break
            pc, op, arg = insns[i]
            if pc in seen:
                if seen[pc][0] != st[0]: notes.add("two depths at %x: %d %d" % (pc, seen[pc][0], st[0]))
                break
            seen[pc] = st; d, bp, r11, ax = st; fall = True; jump = None
            q = re.search(r"(-?(?:0x)?[0-9a-f]*)\(%(rsp|rbp)", arg)
            if q and op != "lea" and not op.startswith("nop"):
                base = d if q[2] == "rsp" else bp
                if base is not None: deep = max(deep, base - signed(q[1].replace("0x", "")))
            if op == "push" or op == "pushq": d += 8
            elif op in ("pop", "popq"):
                d -= 8
                if arg == "%rbp": bp = None
            elif op in ("sub", "add", "subq", "addq") and arg.endswith(",%rsp"):
                s = arg[:-5]; sign = 1 if op.startswith("sub") else -1
                if s.startswith("$"): v = NUM(s[1:].replace("0x", "")); v -= (1 << 64) if v >= 1 << 63 else 0; d += sign * v
                elif s == "%rax" and ax is not None: d += sign * ax
                else: notes.add("sub " + arg)
            elif op == "lea" and arg.endswith(",%rsp"):
                q = re.fullmatch(r"(-?)(?:0x)?([0-9a-f]*)\(%(rsp|rbp)\),%rsp", arg)
                if q: d = (d if q[3] == "rsp" else bp) - (-1 if q[1] else 1) * NUM(q[2])
                else: notes.add("lea " + arg)
            elif op == "lea" and arg.endswith("(%rsp),%r11"): r11 = d - signed(arg[:-11].replace("0x", ""))
            elif op == "lea" and arg.endswith(",%rbp"):
                q = re.fullmatch(r"(-?(?:0x)?[0-9a-f]*)\(%rsp\),%rbp", arg); bp = d - signed(q[1].replace("0x", "")) if q else None
            elif op == "mov" and arg == "%rsp,%rbp": bp = d
            elif op == "mov" and arg == "%rbp,%rsp": d = bp
            elif op in ("leave", "leaveq"): d, bp = bp - 8, None
            elif op == "mov" and re.fullmatch(r"\$0x[0-9a-f]+,%[er]ax", arg): ax = NUM(arg[3:arg.index(",")])
            elif arg.endswith("%rsp") and op not in ("cmp", "test", "cmpq"): notes.add(op + " " + arg)
            elif op.startswith("call"): calls.add(d); q = re.match(r"[0-9a-f]+\b", arg); q = int(q[0], 16) if q else arg; to[q] = max(to.get(q, 0), d)
            elif op in ("ret", "retq", "repz ret", "bnd ret", "hlt", "ud2"): fall = False
            elif op[0] == "j":
                q = re.match(r"([0-9a-f]+)\b", arg); jump = int(q[1], 16) if q else None
                if jump is None: table = st
                if op in ("jmp", "jmpq"): fall = False
                elif i and insns[i - 1][1] == "cmp" and insns[i - 1][2] == "%r11,%rsp" and jump <= pc: jump = None; d = r11  # the probe loop ends at r11
            if op.endswith("ax") is False and op not in ("mov", "call", "callq", "sub") and arg.endswith("ax"): ax = None
            deep = max(deep, d); st = (d, bp, r11, ax)
            if d < 0: notes.add("negative depth"); break
            if jump is not None: todo.append((jump, st))
            if not fall: break
            i += 1
            k = i
            while k < len(at) and at[k] not in starts and insns[k][1].startswith(("nop", "xchg", "cs", "data16")): k += 1
            if op.startswith("call") and (k == len(at) or at[k] in starts): break  # a call that does not return ends its function (__stack_chk_fail)
    return max(calls, default=0), deep, notes, len(calls), to
def own(objdump, file, names):
    text = subprocess.run([objdump, "-d", "--no-show-raw-insn", str(file)], capture_output=True, text=True, check=True).stdout
    insns, entry = [], {}
    for l in text.splitlines():
        m = re.match(r"([0-9a-f]+) <(.+)>:", l)
        if m: entry[m[2]] = int(m[1], 16); continue
        m = re.match(r"\s*([0-9a-f]+):\t(.*)$", l)
        if m:
            t = re.sub(r"\s*#.*$", "", m[2]).split(None, 1)
            if t and t[0] in ("repz", "bnd", "notrack", "rep", "lock", "data16", "cs") and len(t) > 1: t = t[1].split(None, 1)
            if t: insns.append((int(m[1], 16), t[0], re.sub(r"\s*<.*$", "", t[1]).strip() if len(t) > 1 else ""))
    insns.sort(); at = [x[0] for x in insns]
    starts = sorted(entry.values()) + [1 << 62]; out = {}
    for n in names:
        e = entry[n] if n in entry else min(v for k, v in entry.items() if k.startswith(n + "."))  # .su leaves out the number of a clone
        out[n] = walk(insns, at, e, starts[bisect.bisect_right(starts, e)], set(starts))
    return out
def compile(folder, config, include, extra=()):
    gcc, flags = CONFIGS[config] if type(config) is str else config; folder = Path(folder); win = gcc == WIN
    tag = re.sub(r"\W+", "_", str(config)); ob = folder / (tag + ".o")
    m = subprocess.run([gcc, *flags, *extra, *(() if win else ("-isystem", str(include))), "-I", ".", "-fstack-usage", "-c", "program.c", "-o", ob.name], cwd=folder, capture_output=True, text=True)
    if m.returncode: return None, None, m.stderr[-600:]
    su = {}
    for l in ob.with_suffix(".su").read_text().splitlines():
        q = SU.fullmatch(l); assert q and q[1] not in su, l
        if GEN.fullmatch(q[1]): su[q[1]] = int(q[2]); assert q[3] == "static", l
    f = ob
    if not win: f = ob.with_suffix(".x"); subprocess.run(["ld", "--unresolved-symbols=ignore-all", "-e", "a1_root", "-o", str(f), str(ob)], check=True, capture_output=True)
    got = own("x86_64-w64-mingw32-objdump" if win else "objdump", f, su); f.unlink(); ob.unlink(missing_ok=True); ob.with_suffix(".su").unlink()
    return su, got, ""
