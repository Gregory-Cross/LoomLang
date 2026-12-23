"""Old `string` against a new one, on the function alone. python3 -B string_test.py REPO PATCH NEW_FOLDER [gcc|clang]
Takes the text from REPO (a clean checkout of the base) and applies PATCH to a copy. Under AddressSanitizer and UndefinedBehaviorSanitizer. Then the planted wrong versions, each must fail unless it is named harmless."""
import re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
repo, patch, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(); cc = sys.argv[4] if len(sys.argv) > 4 else "gcc"
F = "compiler/m2/runtime/a1_records.c"
def cut(t): a = t.index("static void append("); return t[a:t.index("static void integer(")]
(out / Path(F).parent).mkdir(parents=True); shutil.copy(repo / F, out / F)
subprocess.run(["patch", "-p1", "-s", "-i", str(patch)], cwd=out, check=True)
old, new = cut((repo / F).read_text()), cut((out / F).read_text())
h = (repo / "compiler/m2/runtime/a1.h").read_text(); b = h.index("} line;"); a = h.rindex("typedef struct { char *data;", 0, b)
def run(name, text):
    d = out / name; d.mkdir(); (d / "old.inc").write_text(old); (d / "new.inc").write_text(text); (d / "line.inc").write_text(h[a:b] + "} line;\n")
    subprocess.run([cc, "-std=c11", "-O1", "-g", "-Wall", "-Wextra", "-Wno-misleading-indentation", "-Werror", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-I", str(d), str(HERE / "string_test.c"), "-o", str(d / "t")], check=True)
    r = subprocess.run([str(d / "t")], capture_output=True, text=True, timeout=600)
    e = [l for l in r.stderr.splitlines() if "ERROR" in l or "runtime error" in l]
    return r.returncode, r.stdout, e
code, text, e = run("healthy", new); print(text, *e, sep="\n"); bad = code != 0
def edit(*pairs):
    t = new
    for x, y in pairs: assert t.count(x) == 1, (x, t.count(x)); t = t.replace(x, y)
    return t
trial = "first" in new
v = "*end" if trial else "p[n]"
SCAN = "while (%s >= 32 && %s != '\"' && %s != '\\\\')" % (v, v, v)
COPY, N = ("append(l, s, (size_t)(end - first));", "(size_t)(end - first)") if trial else ("append(l, (const char *)p, n);", "p, n")
PLANTS = {"no backslash in the escape set": edit((SCAN, "while (%s >= 32 && %s != '\"')" % (v, v))),
    "no quote in the escape set": edit((SCAN, "while (%s >= 32 && %s != '\\\\')" % (v, v))),
    "31 taken for a plain byte": edit((SCAN, SCAN.replace("32", "31"))),
    "one byte short": edit((N, N + (" - (end != first)" if trial else " - (n != 0)"))),
    "one byte long": edit((N, N + " + 1")),
    "bytes from 128 read as signed": edit((SCAN, SCAN.replace("%s >=" % v, "(signed char)%s >=" % v))),
    "the whole function reads signed bytes": edit((SCAN, SCAN.replace("%s >=" % v, "(signed char)%s >=" % v)), ("for (const unsigned char *p = (const unsigned char *)s;", "for (const signed char *p = (const signed char *)s;")),
    "DEL taken for an escape": edit((SCAN, SCAN[:-1] + " && %s != 127)" % v)),
    "the scan starts one byte late": edit((SCAN, ("++end; " if trial else "n = 1; ") + SCAN)),
    "no closing quote": edit((COPY + "\n        put(l, \"\\\"\");", COPY)) if trial else edit(("    }\n    put(l, \"\\\"\");\n}", "    }\n}"))}
# In the TRIAL text a scan that stops too early only takes the old loop, which is right: these two are slower, not wrong.
HARMLESS = {"bytes from 128 read as signed", "DEL taken for an escape"} if trial else set()
for name, t in PLANTS.items():
    try: code, text, e = run(re.sub(r"\W+", "-", name), t); first = next((l for l in text.splitlines() if "DIFFERENT" in l), e[0] if e else "")
    except subprocess.TimeoutExpired: code, first = "timeout", "does not end"
    print("planted: %-36s %s  %s" % (name, "seen" if code else "same bytes, as expected" if name in HARMLESS else "NOT SEEN", re.sub(r"^\S*/|0x[0-9a-f]+|==\d+==", "", first)[:110])); 
    if bool(code) == (name in HARMLESS): bad = True
print("FAILED" if bad else "all as expected"); sys.exit(bad)
