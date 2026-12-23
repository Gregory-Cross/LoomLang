"""The corrected notation.py: same texts as before on the good cases, refusals on the bad ones. argument: path of the patched notation.py"""
import sys, collections, re
import forms; from forms import *
import attack, draw_rules, glob
M = load("patched", sys.argv[1]); C = collections.Counter()
D = load("de", os.path.join(HERE, "..", "shared", "draw_earlier.py"))
progs = [draw_rules.document(i)[0]["program"] for i in range(600)] + [D.document(i, 379)["program"] for i in range(200)] + [json.load(open(f))["program"] for f in glob.glob(S + "/b/0379/dot-deliveries/*DOT-0379-*/programs/*.start.json")]
for g in progs:
    for f, e, p, e0 in (("COMPACT", M.emit_compact, M.parse_compact, N.emit_compact), ("NESTED", M.emit_nested, M.parse_nested, N.emit_nested)):
        t = e(g); C[f, "same text as unpatched and same program back", t == e0(g) and same(p(t), g)] += 1
print(dict(C))
L = ["literal", "one"]; P = attack.P
bad = dict(two_subpatterns=P(dict(r=L), f=dict(parameters=["q"], rules=[dict(patterns=[["con", "option", 1, [["var", "x"], ["var", "y"]]]], body="a")], sites=dict(a=L))), third_member=P(dict(r=["local", "d.p", "junk"])), memberships=P(dict(r=["call", "d", ["v"], {}], v=L)),
    branch=P(dict(r=["case_of", "a", "option", [[0, "x", "y"]], "z"], a=L, x=L, z=L)), root_and_rules=P(dict(r=L), f=dict(parameters=["q"], root="a", rules=[], sites=dict(a=L))), conditions=P(dict(r=L), f=dict(parameters=["q"], root="a", conditions=[], sites=dict(a=L))), program_member=dict(P(dict(r=L)), version=3),
    balanced_add=P(dict(r=["tuple", ["s", "t"]], s=["prim", "add", ["a", "b", "c"]], t=["prim", "add", ["e"]], a=L, b=L, c=L, e=L)), minus=P(dict(r=["case", "option", -1, "a"], a=L)), true=P(dict(r=["case", "option", True, "a"], a=L)))
for n, g in bad.items():
    for e in (M.emit_compact, M.emit_nested):
        try: e(g); print(n, "ACCEPTED")
        except ValueError as x: C["bad documents refused"] += 1
for n in ("-1", "1_0", "+1", "\u0661", "007"):
    try: M.parse_compact("entry d\ndef d(p) root\n  !a:v:one !k:c:option:%s\nend\n" % n); print(n, "ACCEPTED")
    except ValueError: C["bad numbers refused"] += 1
print({k: v for k, v in C.items() if type(k) is str})
# EXPLICIT belongs to 0374: one function would do
O.word = lambda s: s if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", s) and s not in ("end", "rule") else json.dumps(s, ensure_ascii=False).replace("\x85", "\\u0085").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
print("EXPLICIT with word() corrected:", dict(collections.Counter(there_and_back("EXPLICIT", g)[0] for g in progs)))
