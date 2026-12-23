"""objs.py : the runtime of each edition, main against the final tree: object code by gcc and mingw at -O2, function by function."""
import json, os, re, subprocess, sys, hashlib
from pathlib import Path
W = Path(os.environ["W"]); units = {t: {v[0]: v[1] for v in json.load(open("ct-%s.json" % t))[1].values()} for t in ("base", "tree")}
for cc, dump, inc in (("gcc", "objdump", ["-I", str(W / "tools/checks/shim")]), ("x86_64-w64-mingw32-gcc", "x86_64-w64-mingw32-objdump", [])):
    for ed in ("E1", "E2", "E3"):
        f = {}
        for t in units:
            at = W / "my/objs" / cc / ed / t; at.mkdir(parents=True, exist_ok=True); f[t] = {}
            for n, s in units[t][ed].items(): (at / n).write_text(s)
            for n in [n for n in units[t][ed] if n.endswith(".c")]:
                p = subprocess.run([cc, "-std=c11", "-O2", "-ffunction-sections", *inc, "-I", str(at), "-c", str(at / n), "-o", str(at / (n + ".o"))], capture_output=True, text=True)
                if p.returncode: print(cc, ed, t, n, "FAILED", p.stderr[:300]); continue
                text = subprocess.run([dump, "-dr", "--no-show-raw-insn", at / (n + ".o")], capture_output=True, text=True).stdout
                for name, body in re.findall(r"^[0-9a-f]+ <([^>]+)>:\n(.*?)(?=^\n|\Z)", text, re.M | re.S):
                    f[t][n + ":" + name] = hashlib.sha256(re.sub(r"\.(LC|rdata|rodata)\S*", ".D", body).encode()).hexdigest()
        a, b = f["base"], f["tree"]
        print(cc, ed, len(a), "functions,", "headers/units the same" if units["base"][ed] == units["tree"][ed] else "other text;", "all the same" if a == b else "differ: " + ", ".join(sorted(k for k in {*a, *b} if a.get(k) != b.get(k))))
