"""Tests that leaned on a dear shift of zero. usage: zero_tests.py TREE EVALUATOR"""
import hashlib, importlib.util, json, subprocess, sys
from pathlib import Path
D = Path(sys.argv[1])/"compiler/m2/development"
def edit(f, *ps):
    t = (D/f).read_bytes().decode()
    for a, b in ps: assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, b)
    (D/f).write_bytes(t.encode())
edit("a4_compared.py",
 ("""    ("the point 1 is held against the whole C", [(EVENT, 'a1_short(c,r->spent.c+1):0;',
      'a1_short(c,1):0;')],
     'point-1-40', ('shl', 0), 0, '', OTHER, {}),
""", """    ("a shifted zero is not known by its mark", [(EVENT, 'op==A4_SHL && m1_nat_zero(&x->n)',
      'false')],
     'shl-0-6', ('shl', 0), 0, '', OTHER, {}),
"""),
 ("""    ("the image of the point is always 1", [(EVENT, 'N(image?e->short_point:1);',
      'N(1);')],
     'border-1-5-2-14', ('shl', 0), 0, '', OTHER, {}),
""", """    ("a shifted zero pays for the digits of the amount", [(NAT, 'gamma=1; c=1; break; }',
      'gamma=b; c=1; break; }')],
     'shl-0-6', ('shl', 0), 0, '', OTHER, {}),
"""),
 ("p=width(2*(R+2)); T=4*p; gamma=b+1+R;", "p=width(2*(R+2)); T=4*p; gamma=b+R;"), ("p=width(2*(R+1)); T=4*p; gamma=b+1+R;", "p=width(2*(R+1)); T=4*p; gamma=b+R;"))
edit("a4_ends.py",
 ('def after_fifty(name, last, digits=5000):\n    """The 50 shifts, each in a let, then the event `last` on two reads of the parameter."""\n    sites, pool = {}, dict(zero=0, x=2**(digits - 1))\n', 'def after_fifty(name, last, digits=5000):\n    """50 products, each in a let, then the event `last` on two reads of the parameter. Their images have a smaller greatest number, see SMALL."""\n    sites, pool = {}, dict(x=2**(digits - 1), y=2**999)\n'),
 ('"s%d" % k: ["prim", "shl", ["z%d" % k, "a%d" % k]], "z%d" % k: ["literal", "zero"], "a%d" % k: ["literal", "p%d" % k]})\n        pool["p%d" % k] = 2**(k + 12)\n', '"s%d" % k: ["prim", "mul", ["z%d" % k, "a%d" % k]], "z%d" % k: ["literal", "y"], "a%d" % k: ["literal", "y"]})\n'),
 ('shift = lambda a, b: ["prim", "shl", [a, b]]\n', 'shift = lambda a, b: ["prim", "shl", [a, b]]\n'),
 ('dict(x=1, far=2000001)), "record bytes at d.r visit 2"', 'dict(x=1, far=2000001)), "record bytes at d.r visit 2"'),
 ("STARTS = list(starts())\n", 'STARTS = list(starts())\n# No start can spend 2^64 units of work in a short time. So the images of account-... are built with a greatest number that is just above what the fifty products\n# and the reads have spent. a4_nat.c doesn\'t see it.\nSPENT = @@\nSMALL = (HEADER, "#include <stdint.h>\\n", "#include <stdint.h>\\n#undef SIZE_MAX\\n#define SIZE_MAX ((size_t)%d)\\n" % (SPENT + 1))\n'),
 ("        program = build(\"%s, %s\" % (name, observer), document, mode, edits)\n", "        program = build(\"%s, %s\" % (name, observer), document, mode, [*edits, SMALL] if document[\"start\"].startswith(\"account-\") else edits)\n"))
def ev(d):
    w = json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode()+b"\n"
    return lambda o: subprocess.run([sys.argv[2], "ENDS/"+d["start"], o, "program-stdin", str(len(w))], input=w, capture_output=True, timeout=100)
p = D/"a4_ends.py"; s = p.read_bytes().decode(); p.write_bytes(s.replace("SPENT = @@", "SPENT = 1").encode())
sys.dont_write_bytecode = True; sys.path[:0] = [str(D), str(D.parent/"machine"), str(D.parent)]; sys.set_int_max_str_digits(0); import a4_ends as A
kept, spent = json.loads((D/"a4_ends.json").read_text()), set()
for d, limit in A.STARTS:
    w = json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode()+bytes([10])
    for o in ("ordinary", "linked-exact"):
        n = kept[d["start"]][o][1]; q = subprocess.Popen([sys.argv[2], "ENDS/"+d["start"], o, "program-stdin", str(len(w))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); q.stdin.write(w); q.stdin.close()
        L = [q.stdout.readline().rstrip(bytes([10])) for _ in range(n)]; q.kill(); q.wait(); assert L[-1]      # only the lines before the limit: what follows can take the evaluator minutes
        if limit.startswith("account"): spent.add(json.loads(L[n-1])["committed_pair"][0])
        now = hashlib.sha256(b"\n".join(L[:n])+b"\n").hexdigest(); print(d["start"], o, "same" if now == kept[d["start"]][o][2] else "new"); kept[d["start"]][o][2] = now
assert len(spent) == 1, spent; p.write_bytes(s.replace("SPENT = @@", "SPENT = %d" % spent.pop()).encode())
(D/"a4_ends.json").write_bytes(("{\n"+",\n".join('"%s":%s' % (k, json.dumps(v, separators=(",", ":"))) for k, v in kept.items())+"\n}\n").encode())
t = p.read_bytes().decode()
for name, left, code, streams, words in A.REFERENCE:
    d = A.start(name, dict(r=["prim", "shl", ["a", "b"]], a=["literal", left], b=["literal", "far"]), "r", dict(x=2, one=1, zero=0, far=8000000))
    for o, (n, h) in streams.items(): r = ev(d)(o); assert (r.returncode, r.stdout.count(b"\n")) == (code, n), (name, r.returncode, r.stderr); t = t.replace(h, hashlib.sha256(r.stdout).hexdigest())
p.write_bytes(t.encode())
