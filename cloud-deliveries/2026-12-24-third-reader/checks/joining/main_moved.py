"""main went on to 9100b7f1, with 12 of the 25 base patches and one new sentence in README.md. Fits plan.json and the owner's a. python3 main_moved.py DELIVERY CLONE(all letters, with main fetched)"""
import json, subprocess, sys
from pathlib import Path
D, G = Path(sys.argv[1]).resolve(), sys.argv[2]; NEW = "9100b7f13a1c826e3015a754669834c2f6ff6947"
def git(*a, i=None): return subprocess.run(["git", *a], cwd=G, input=i, capture_output=True, check=True).stdout
f = D/"plan.json"; p = json.loads(f.read_text()); p["main"] = NEW
p["before"] = [b for b in p["before"] if "three-proofs-read" not in b[0] and "proofs-go" not in b[0]]; assert len(p["before"]) == 2
f.write_text(json.dumps(p, indent=0, ensure_ascii=False) + "\n")
a = git("log", "--format=%H", "--fixed-strings", "--grep", "Say on the pages for visitors that there are two editions", "-1").decode().strip()
row = lambda t: [l for l in t.split("\n") if l.startswith("| Proofs |")][0]
now, was = git("show", NEW + ":README.md").decode(), git("show", a + "~1:README.md").decode(); assert was.replace(row(was), row(now)) == now
git("checkout", "-q", a + "~1"); (Path(G)/"README.md").write_text(now, encoding="utf-8"); git("commit", "-qam", "front page of main")
git("restore", "--source", a, "--staged", "--worktree", "."); (D/"owner/a-two-editions.patch").write_bytes(git("diff", "--cached", "--full-index", "--binary", "HEAD"))
