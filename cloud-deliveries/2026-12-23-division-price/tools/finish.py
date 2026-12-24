"""The example line of E4-i from a run of the evaluator, and the digests that the page and checks.json name. usage: finish.py EVALUATOR"""
import hashlib, json, subprocess, sys, re
E = "compiler/m2/editions/E4/"; read = lambda f: open(E+f, "rb").read(); sha = lambda b: hashlib.sha256(b).hexdigest()
t = read("EDITION.md").decode(); lines = t.split("\n")
at = next(i for i, l in enumerate(lines) if l.startswith('{"batch":"B","start":"s"')); data = (lines[at]+"\n").encode()
out = subprocess.run([sys.argv[1], "B/s", "ordinary", "program-stdin", str(len(data))], input=data, capture_output=True, check=True).stdout.decode().splitlines()
new = [l for l in out if json.loads(l).get("event") == "divmod"]; assert len(new) == 1
at = next(i for i, l in enumerate(lines) if l.startswith('{"activation":1,') and '"event":"divmod"' in l); lines[at] = new[0]; t = "\n".join(lines)
for f in ("MEMBERS.md", "DIVISION-PRICE.md", "descriptor.json"):
    t, n = re.subn(r"(\(%s\) \| `)[0-9a-f]{64}" % re.escape(f), lambda m: m[1]+sha(read(f)), t); assert n == 1, f
open(E+"EDITION.md", "wb").write(t.encode())
c = read("checks.json").decode(); open(E+"checks.json", "wb").write(re.sub(r"[0-9a-f]{64}", sha(read("descriptor.json")), c).encode())
print(json.loads(new[0])["event_debit"])
