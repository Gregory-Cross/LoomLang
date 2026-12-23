"""The main reviewer's own look: flat and calls of 1000 branches, .su against the machine code. python3 -B spot.py COMPILER_FOLDER(old or new compiler/m2) NEW_FOLDER GCC [OPTION...]"""
import re, subprocess, sys, json
from pathlib import Path
M2, OUT, CC = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]; sys.path[:0] = [str(M2 / "machine")]; sys.set_int_max_str_digits(0); import a1_bundle
INC = [] if "mingw" in CC[0] else ["-isystem", str(Path(__file__).resolve().parents[1] / "shared/include")]
def doc(n, calls):
    s = {"q": ["local", "d.p"], "a": ["case_of", "q", "c", [[i, "r%d" % i] for i in range(n)], None]}
    for i in range(n): s.update({"r%d" % i: ["call", "h", ["x%d" % i, "y%d" % i]] if calls else ["prim", "add", ["x%d" % i, "y%d" % i]], "x%d" % i: ["local", "d.a.b%d" % i], "y%d" % i: ["literal", "k"]})
    f = dict(d=dict(parameters=["p"], root="a", sites=s))
    if calls: f["h"] = dict(parameters=["u", "v"], root="s", sites=dict(s=["prim", "add", ["l", "m"]], l=["local", "h.u"], m=["local", "h.v"]))
    return dict(batch="R", start="S", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
        pool=dict(k=7, c=["case", "c", n, 3, "k"]), admissions=dict(h="c"), offered=["h"], grant=dict(W=10**5, C=10**5), declarations=[["c", n]], program=dict(entry="d", definitions=f), selection=["d", "entry", 1], builtin_pool=[])
for calls in (False, True):
    f = OUT / ("calls" if calls else "flat"); f.mkdir(parents=True); u, _ = a1_bundle.bundle(json.dumps(doc(1000, calls)).encode(), "production", None, 0); [(f / n).write_bytes(b) for n, b in u.items()]
    subprocess.run([*CC, "-std=c11", "-O0", "-fno-inline", "-fno-lto", *INC, "-fstack-usage", "-c", "program.c", "-o", "p.o"], cwd=f, check=True)
    su = {m[1]: int(m[2]) for m in re.finditer(r":(root|definition_\d+)\t(\d+)", (f / "p.su").read_text())}; code = {}
    for m in re.finditer(r"<(root|definition_\d+)>:\n(.*?)(?=\n\n|\Z)", subprocess.run(["objdump", "-d", "--no-show-raw-insn", "p.o"], cwd=f, capture_output=True, text=True).stdout, re.S):
        pushes = len(re.findall(r"\tpush ", m[2])); subs = re.findall(r"\tsub +\$0x([0-9a-f]+),%rsp", m[2]); big = re.findall(r"\tmov +\$0x([0-9a-f]+),%eax\n[^\n]*call[^\n]*\n(?:[^\n]*R_[^\n]*\n)?[^\n]*sub +%rax,%rsp", m[2])
        lea = re.findall(r"\tlea +-0x([0-9a-f]+)\(%rsp\),%r11", m[2]); sum_ = 8 + 8 * pushes + sum(int(x, 16) for x in big) + (int(lea[0], 16) + sum(int(x, 16) for x in subs if x != "1000") if lea else sum(int(x, 16) for x in subs)); code[m[1]] = sum_
    print(f.name, " ".join(CC), "su", su, "code", code, "equal" if su == code else "DIFFERENT", flush=True)
