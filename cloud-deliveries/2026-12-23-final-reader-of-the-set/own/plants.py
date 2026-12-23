"""Plants one fault at a time in page_eval.py (a text replacement in memory) and asks which documents of the set notice it.
  python3 plants.py [NAME...]   A fault that no document notices is a hole of the set."""
import sys, json, gzip, threading, types, re
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent
import os
T = Path(os.environ.get("SET", "/tmp/w/repo/compiler/m2/editions/E3/tests"))
SRC = (HERE / "page_eval.py").read_text()
# name: (sort, sentence or mistake, old, new)
P = dict(
 s01=("sentence", "Omit builtin_none / a site: the inner event has the lower number (visit counted at the quote)", None, None),
 s02=("sentence", "S for Add is {a+1} if a=b>=2, otherwise {m,m+1}", "[A + 1] if A == B >= 2 else [m, m + 1]", "[A + 1] if A == B else [m, m + 1]"),
 s03=("sentence", "S for Sub is [1,a] if a=b+1", "if A >= B + 2: S = [A - 1, A]", "if A >= B + 1: S = [A - 1, A]"),
 s04=("sentence", "PositionCheck has one access if bits(i)<=bits(j) and j>0", "if j and bits(i) <= bits(j) else []", "if j else []"),
 s05=("sentence", "the same with j=0: an index into the empty tuple is not looked at", "if j and bits(i) <= bits(j) else []", "if bits(i) <= bits(j) else []"),
 s06=("sentence", "The paid_event of a bare none ... if that subject is a bare none itself, the same rule gives its payment", "supply=r.supply)", "supply=r.paid)"),
 s07=("sentence", "A nested call supplies its caller-site Commit, also when its body ends in a bare none", "return R(r.v, paid)", "return R(r.v, paid if r.origin is None else None, r.origin, paid)"),
 s08=("sentence", "same for a ruled body", "return R(s.eval(t, rule[\"body\"], new, fresh).v, paid)", "r = s.eval(t, rule['body'], new, fresh); return R(r.v, paid if r.origin is None else None, r.origin, paid)"),
 s09=("sentence", "pending_primitives is there at a stop before the quote, also when empty", "if s.pp or after == \"before-quote\"", "if s.pp"),
 s10=("sentence", "On committed failure emit no such cut", "except Stop as e:\n            s.structure(\"analysis-subject-cut\", d, o, act, stop=e.stop, **four)", "except End as e:\n            s.structure(\"analysis-subject-cut\", d, o, act, stop=getattr(e, 'stop', {}), **four)"),
 s11=("sentence", "discarded_bindings of a head that fails later", "discarded_bindings=rows", "discarded_bindings=[]"),
 s12=("sentence", "sample at once after the selected Commit, not at the end", "s.sample or", "(s.sample[0], [s.W, s.C]) if s.sample else"),
 s13=("sentence", "width_evidence is a set for Sub only if a>=b+2, else an interval, also if both ends are equal", "else: S = (1, 1) if A < B else", "elif A < B: S = [1]\n            else: S = (1, 1) if A < B else"),
 s14=("sentence", "The rules are tried from zero in every activation, an empty child list asks for the empty tuple by contents", "if v.kind != \"t\" or v.slots: why", "if v is not s.empty: why"),
 s15=("sentence", "Retain binary amounts by h: every case and tuple is one", "h = property(lambda s: bits(s.num) if s.kind == \"n\" else 1)", "h = property(lambda s: bits(s.num) if s.kind == 'n' else 1 if s.kind == 't' else s.slots[0].h)"),
 s16=("sentence", "digits differ last at bit zero / equal numbers read all, first_difference null", "for i in range(m - 1, (first or 0) - 1, -1)", "for i in range(m - 1, (first or 0) - (first is not None), -1)"),
 s17=("sentence", "pending_construction is left out when there is none, also before the quote", "if s.pc: L", "if s.pc or after == \"before-quote\": L"),
 s18=("sentence", "holds_reached: Add at a refused size holds [w,0] only; ConstructionCheck releases", "L.update(deficits=[0, c - C], holds_released=[[w, 0]])", "L.update(deficits=[0, c - C])"),
 s19=("sentence", "In a stop under the hold Add and Sub have their route", "if arith: L[\"primitive\"][\"route\"] = arith[\"route\"]", "pass"),
 s20=("sentence", "a PairCheck states both also when work fails", "construction_affordable=c <= C)", "**({} if w > W else dict(construction_affordable=c <= C)))"),
 # what a reader of the page is likeliest to get wrong
 m01=("mistake", "equal contents share a name, as in editions 1 and 2", "v.ref = s.name()\n                return dict(header=v.header(), slots", "v.ref = s.none.ref if v.header() == s.none.header() and v.slots[0].slots == [] and v.slots[0].kind == 't' else s.name()\n                return dict(header=v.header(), slots"),
 m02=("mistake", "a computed zero is called canonical zero", "x.ref = s.name()\n                return dict(route=\"tuple\"", "x.ref = s.name() if j else ['canonical', 'natural-zero']\n                return dict(route=\"tuple\""),
 m03=("mistake", "Add asks for the size of the result (m+1) in S also as construction: a+b+m+4p.. scratch p from 2(a+b+1)", "bits(2 * (A + B + 2))", "bits(2 * (A + B + 1))"),
 m04=("mistake", "the visit of a site is counted before its operands are evaluated", None, None),
 m05=("mistake", "a subject that is no case of the choice runs else", "if v.kind != \"c\" or v.tag[:2] != (n[2], count):", "if n[4] is not None and (v.kind != 'c' or v.tag[:2] != (n[2], count)):\n            s.structure('analysis-select', d, o, act, selection=dict(kind='else', body=so(d, n[4])), **m)\n            return s.eval(d, n[4], act, env)\n        if v.kind != \"c\" or v.tag[:2] != (n[2], count):"),
 m06=("mistake", "zero in the pool is seeded only when a root reaches it", "if any(v == (\"n\", 0) for v in D.pool.values()): ctx", "if any(s.val[l].num == 0 and l in {d['admissions'][d['offered'][0]], *d['builtin_pool'], *(x[1] for f in D.defs.values() for x in f['sites'].values() if x[0] == 'literal')} for l in s.val): ctx"),
 m07=("mistake", "an unrooted empty tuple or none of the pool is used as the constant", "if l in rooted:", "if True:"),
 m08=("mistake", "a failure is reported with cuts and an axis / arguments rendered as text also for naturals", "arguments=[x.num if x.kind == \"n\" else t for", "arguments=[t for"),
 m09=("mistake", "bound_at_prefix of a branch binder taken when the analysis was entered", "branch_position=i, bound_at_prefix=s.commits", "branch_position=i, bound_at_prefix=four['subject_prefix_before']"),
 m10=("mistake", "a refused pair names construction when both fail", "if w > W: return refuse(\"work\", check)\n                if c > C: return refuse(\"construction\", check)", "if c > C: return refuse(\"construction\", check)\n                if w > W: return refuse(\"work\", check)"),
 m11=("mistake", "contributions of a formation read at the quote, so that a frame shows none while a child runs", "if s.pc: L[\"pending_construction\"] = s.pc", "if s.pc: L[\"pending_construction\"] = [dict(x, contribution_reads=[]) for x in s.pc]"),
 m12=("mistake", "bindings are kept in one table by their written names, and an arm leaves its own behind", "return s.eval(d, b, act, {**env, (\"arm\", o, i): (x, bind)})", "env['rule', i, 'b%d' % i] = (x, bind) if o == 'r%d' % i and ('rule', i, 'b%d' % i) in env else env.get(('rule', i, 'b%d' % i)); return s.eval(d, b, act, {**env, (\"arm\", o, i): (x, bind)})"),
 m13=("mistake", "names sorted by code points of UTF-16 or by locale, not by UTF-8 bytes", "sorted(x, key=lambda s: s.encode())", "sorted(x, key=lambda s: s.encode('utf-16-be'))"),
 m14=("mistake", "a written literal in an uncalled definition is no root", "for f in D.defs.values() for x in f[\"sites\"].values() if x[0] == \"literal\")}", "for f in [D.defs[D.entry]] for x in f[\"sites\"].values() if x[0] == \"literal\")}"),
 m15=("mistake", "compare reads equal widths from the lowest digit", "for i in range(m - 1, (first or 0) - 1, -1)", "for i in range((first or 0), m)"),
 m16=("mistake", "a local of two binders of one written name is read from the inner one, not refused", "if len(hit) != 1: bad", "if not hit: bad"),
 m17=("mistake", "a repeated branch number out of range is counted once", "if n and j >= c: g(", "if n and j >= c and j not in had: g("),
 m18=("mistake", "option declared twice counts two", "if n in early: g(", "if n in early and n not in BUILTIN: g("),
 m19=("mistake", "coverage of the screen: operands in rules after the first all-variable head", "if allvars(r): break\n        while", "\n        while"),
 m20=("mistake", "the size of a printed value: a shared part printed once", "todo += [v.slots[i - 1], a(", "todo += [v.slots[i - 1] if v.slots[i - 1] not in v.slots[:i - 1] else str(v.slots[i - 1].num), a("),
 m21=("mistake", "head_coverage is unestablished only if the first head has a constructor", "any(map(allvars, f[\"rules\"]))", "allvars(f[\"rules\"][0])"),
 m22=("mistake", "manifest left out when no definition has rules", "if D.profile == \"a3b-pair\":\n            cov", "if D.profile == \"a3b-pair\" and any('rules' in f for f in D.defs.values()):\n            cov"),
 m23=("mistake", "a refused ruled call writes its unreached line after the cuts, or none", "if kind == \"call\" and stop[\"phase\"] == \"WorkCheck\" and", "if False and"),
 m24=("mistake", "an interrupted ruled call also writes unreached", "stop[\"phase\"] == \"WorkCheck\" and \"rules\"", "\"rules\""),
 m26=("mistake", "any option.0 of the roots is taken for the none", "x.tag == (\"option\", 2, 0) and x.slots[0].kind == \"t\" and not x.slots[0].slots", "x.tag == (\"option\", 2, 0)"),
 m27=("mistake", "the screen doesn't look into fields, payloads and the initializer of a let", "elif k == \"tuple\": kids = s[1]\n            elif k == \"case\": kids = s[3:]\n            elif k == \"prim\": kids = ops", "elif k == \"prim\": kids = ops"),
 m28=("mistake", "Sub of equal widths: [1,a-1] without the max", "(1, max(1, A - 1))", "(1, A - 1)"),
 m29=("mistake", "Sub with a<b: [1,a] as for the next case", "(1, 1) if A < B else", "(1, A) if A < B else"),
 m30=("mistake", "strings that Unicode calls equivalent name one choice", "many.setdefault(n_, [])", "many.setdefault(__import__('unicodedata').normalize('NFC', n_), [])"),
 m31=("mistake", "the characters of a string pass for a list of names", "strs = lambda x: type(x) is list and", "strs = lambda x: type(x) in (list, str) and"),
 m25=("mistake", "an entry event says activation 1", "s.event(\"entry\", D.entry, \"entry\", None,", "s.event(\"entry\", D.entry, \"entry\", 1,"),
)
VIS = ("s.visits[d, o] = visit = s.visits.get((d, o), 0) + 1", "visit = s.pre.pop() if kind in ('call','tuple','case','add','sub','compare','get','length') else s.visits.get((d, o), 0) + 1; s.visits[d, o] = max(visit, s.visits.get((d, o), 0))")
VIS2 = ("def children(s, stack, kind, d, o, act, kids, env):", "def children(s, stack, kind, d, o, act, kids, env):\n        s.visits[d, o] = s.visits.get((d, o), 0) + 1; s.pre = getattr(s, 'pre', []); mine = s.visits[d, o]")
VIS3 = ("        return got, fr\n", "        s.pre.append(mine)\n        return got, fr\n")

def source(name):
    if name is None: return SRC
    if name in ("s01", "m04"): edits = [VIS, VIS2, VIS3]
    else: edits = [P[name][2:]]
    t = SRC
    for a, b in edits:
        assert t.count(a) == 1, (name, t.count(a), a)
        t = t.replace(a, b)
    return t

exp = [json.loads(l) for l in open(T / "expected.jsonl")]
rec = {(a, b): c for a, b, c in (json.loads(l) for l in gzip.open(T / "records.jsonl.gz", "rt", encoding="utf-8", newline="\n"))}
kind = lambda m: re.findall(r"has (\d+) pre-entry", m) or re.findall(r"at byte (\d+)", m)
def noticed(name):
    m = types.ModuleType("e"); exec(compile(source(name), name or "sound", "exec"), m.__dict__)
    out = []
    def f():
        for r in exp:
            raw = (T / "documents" / (r["name"] + ".json")).read_bytes()[:-1]
            for o, e in r["answers"].items():
                try: c, t, w = m.answer(raw, o)
                except BaseException as x: c, t, w = 1, "", repr(x)
                if c != e["exit"] or (t != rec[r["name"], o] if c == 0 else kind(w) != kind(e["words"])): out.append(r["name"]); break
    sys.setrecursionlimit(10 ** 5); threading.stack_size(1 << 28)
    t = threading.Thread(target=f); t.start(); t.join()
    return name, out

if __name__ == "__main__":
    names = sys.argv[1:] or [None, *P]
    with ProcessPoolExecutor(4) as ex:
        for n, out in ex.map(noticed, names):
            print("%-6s %3d  %s\n            %s" % (n or "sound", len(out), P[n][1] if n else "no fault planted", " ".join(out[:3]) or "NOBODY NOTICES"))
