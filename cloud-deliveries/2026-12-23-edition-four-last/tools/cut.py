"""cut.py REPO BASE BEFORE FINAL OUT NAME : the series of seven patches as commits on BASE, from the tree FINAL. BEFORE is FINAL without the calls in last place and the driver's check (a tree).
Also a branch NAME with one commit each. After the last commit the tree is FINAL's, byte for byte."""
import re, subprocess, sys
from pathlib import Path
repo, base, P, F, out, name = sys.argv[1:]; out = Path(out); out.mkdir(parents=True, exist_ok=True); wt = out.with_name(out.name + ".wt")
def git(*a, at=wt, raw=False): r = subprocess.run(["git", "-C", str(at), *a], capture_output=True, check=True).stdout; return r if raw else r.decode()
if wt.exists(): git("worktree", "remove", "--force", str(wt), at=repo)
git("worktree", "add", "-q", "-B", name, str(wt), base, at=repo)
D = "compiler/m2/development/"; changed = lambda t, *p: [x for x in git("diff", "--name-only", "--no-renames", base, t, "--", *p).split("\n") if x]
J = [f for f in changed(P, "compiler") if re.search(r"check_pins|a4_ends|a1_emit\.py|a1_compare\.py|broken_off|long_rows|stream_compare|/integration/", f)]
E = changed(P, "compiler/m2/editions/E4"); C = [f for f in changed(P, "compiler") if f not in J and f not in E]
parts = [("1-evaluator", P, "Teach the reference evaluator the seven operations of a4-pair, at the prices of edition 4", [".gitattributes", "reference/ocaml"]), ("2-edition", P, "Add edition 4: its page, members, division, descriptor and test set", E), ("3-compiler", P, "Let compiled programs of a4-pair do the seven operations", C + ["compiler/m2/machine/a1_emit.py"]),
    ("4-judges", P, "Teach the comparers, the long rows and the gate to judge edition 4 as its page does", J), ("5-last-place", F, "Let a compiled program of a4-pair hand over a call of another definition in last place", ["compiler/m2", "examples"]),
    ("6-design", F, "Enter the decisions on edition 4 in the design and the register", ["docs"]), ("7-lean", F, "Add the Lean text of edition 4", ["reference/lean", "compiler/check_pins.py"])]
for n, tree, message, paths in parts:
    files = [x for x in git("diff", "--name-only", "--no-renames", "HEAD", tree, "--", *paths).split("\n") if x]
    gone = [f for f in files if subprocess.run(["git", "-C", str(wt), "cat-file", "-e", f"{tree}:{f}"], capture_output=True).returncode]; assert not gone, gone
    git("checkout", "-q", tree, "--", *files)
    if n == "3-compiler":      # the name of the long rows goes with the judges, else long_rows_test.py fails after this patch
        p = wt/"compiler/m2/machine/a1_emit.py"; t = p.read_bytes(); assert t.count(b',"E4-A4-LONG":"a4-pair"}') == 1; p.write_bytes(t.replace(b',"E4-A4-LONG":"a4-pair"}', b"}")); git("add", "-u")
    if n == "4-judges":        # what check_pins.py says of the Lean text goes with it
        p = wt/"compiler/check_pins.py"; t = p.read_bytes(); a = re.findall(rb'    later = root / "reference/lean/E4/checks/later.py"\n(?:.*\n)*?    pin\(later, [^\n]*\n', t); assert len(a) == 1; p.write_bytes(t.replace(a[0], b"")); git("add", "-u")
    git("commit", "-q", "-m", message); (out/(n + ".patch")).write_bytes(git("diff", "--binary", "--full-index", "HEAD~1", "HEAD", raw=True))
    names = [git("rev-parse", "--short=7", "HEAD:" + x).strip() for x in ("compiler/m2/editions", "compiler/m2/machine", "compiler/m2/runtime", "compiler/m2/integration", "reference/ocaml/src")]
    print("| `%s` | %s |%s" % (n, " | ".join("`%s`" % x for x in names), git("diff", "--shortstat", "HEAD~1", "HEAD").rstrip()))
rest = git("diff", "--stat", F, "HEAD"); print("the end is the tree of", F if not rest else "NOT " + rest)
