"""Plants one fault at a time in a copy of the patched evaluator, builds it and runs compare.py on it.
plant.py REPO BUILD.py OUT [names]   REPO: a tree with patches/1-evaluator.patch; BUILD.py: live-memory-both-rules/checks/build.py"""
import sys, shutil, subprocess, concurrent.futures as F
from pathlib import Path
repo, build, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); here = Path(__file__).parent
P = {'limit-strict': ("Nat.compare amount limit <= 0", "Nat.compare amount limit < 0"),
 'peak-after-commit-only': ("if affordable then largest := Nat.max !largest amount;", "ignore affordable;"),
 'calls-kept-at-return': ("(calls := !calls - opened; floors", "(floors"),
 'keeps-nothing': ("then 1 + kept (List.length completed) else 0", "then 1 + 0 * kept (List.length completed) else 0"),
 'jump-asks': ("if limited && not (Hashtbl.mem jumps (env.d.name, occurrence))\n", "if limited\n"),
 'arguments-count': ("then 1 + kept (List.length completed) else 0", "then 1 + kept (List.length completed) + List.length completed else 0"),
 'dead-values-stay': ("owners.alive <- Nat.sub_trunc owners.alive b.cost;", ""),
 'floor-not-reset': ("(position (List.length completed - 1) (current ()).owners.top).older :: !floors", "List.hd !floors :: !floors"),
 'live-before-construction': ("        if construction_ok then\n          match live_check", "        if construction_ok || limited && not (fst (live_check qc)) then\n          match live_check"),
 'jump-keeps-binders': ("      leave_activation owners arguments activation\n  | _", "      ()\n  | _"),
 'no-check-of-sums': ("(match live_check construction with", "(match live_check Nat.zero with")}
def one(n):
    a, b = P[n]; d = out / n; shutil.copytree(repo, d / 'repo', ignore=shutil.ignore_patterns('.git', 'playground', 'examples'))
    f = d / 'repo/reference/ocaml/src/program.ml'; s = f.read_text(); assert s.count(a) == 1, (n, s.count(a)); f.write_text(s.replace(a, b))
    q = subprocess.run([sys.executable, build, d / 'repo', d / 'img'], capture_output=True, text=True)
    if q.returncode: return n, 'no build ' + q.stdout[-300:]
    q = subprocess.run([sys.executable, here / 'compare.py', d / 'img/evaluator', '0', '25'], capture_output=True, text=True)
    return n, [l for l in q.stdout.splitlines() if l.startswith('differences')][0].split('{')[0] if 'differences' in q.stdout else q.stderr[-200:]
with F.ThreadPoolExecutor(4) as e:
    for n, r in e.map(one, sys.argv[4:] or P): print('%-26s %s' % (n, r), flush=True)
