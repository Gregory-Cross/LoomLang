"""Planted faults of the measured width: what the whole-stream comparison sees, and what the check sees.

usage: python3 -B faults.py REPOSITORY EVALUATOR TOOLS SHIM SCRATCH [guard|length|earlier]
Two sets of runs, observer ordinary: `repo` is every start of edition 3 in the repository with a natural Add or Sub or a Length,
`own` is 60 pairs at the word boundaries, each with three grants (enough, exactly enough, one construction less) and a held stop;
with length, `own` is six tuples whose length is taken with enough of both.
Per fault and set, without the check: runs whose stream or exit is not the evaluator's. With the check, those same runs by ending:
width = "digit width", fill = an older fault text, silent = exit 0 or 3 with a wrong stream,
late = a fault after a wrong record of an earlier event.
guard and length run the same table with the PROPOSED guards of REVIEW.md in the place of the check.
earlier: the check, and `repo` is every start of editions 1 and 2 with a natural Add or Sub, frozen starts of A-1 included."""
import collections, json, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
import widths as K
repo, exe, tools, shim, scratch, *kind = sys.argv[1:]
T = K.tools(tools); C = T.Compiler(repo, shim, pathlib.Path(scratch) / "faults")
R, N, M = K.RUNTIME, K.NAT, K.M1
END, SET = "    return add ? q->m+carry : (carry ? 1 : width);\n", "    e->request.c=width;\n"
SCAN = "size_t nat_size_%s(const m1_nat *x,const m1_nat *y,const a1_quote *q,void *ctx) {\n"
LENGTH = "    size_t width=bits(x->arity);\n"; FILLED = "    b->width=width;\n    for (size_t i=0;i<b->n.count;++i) b->n.limbs[i]=(uint32_t)(x->arity>>(32*i));\n"
FAULTS = [  # name, edits
    ("1 add: the last carry is lost", [(N, END, END.replace("q->m+carry", "q->m"))]),
    ("2 add: always one bit for a carry", [(N, END, END.replace("q->m+carry", "q->m+1"))]),
    ("3 sub: the floor is not measured", [(N, END, END.replace("(carry ? 1 : width)", "width"))]),
    ("4 sub: one bit short", [(N, "width=i+1;", "width=i?i:1;")]),
    ("5 sub: the width of the left operand", [(N, END, END.replace("(carry ? 1 : width)", "(carry ? 1 : q->a)"))]),
    ("6 both: whole words", [(R, SET, "    width=(width+31)/32*32;\n" + SET)]),
    ("7 both: the scan stops after a word", [(N, "i<q->m;++i) {\n        unsigned a", "i<q->m && i<32;++i) {\n        unsigned a")]),
    ("8 add: wrong only from 64 bits up", [(N, END, END.replace("q->m+carry", "q->m+(q->m<64?carry:0)"))]),
    ("9 the price is the upper bound", [(R, SET, "    e->request.c=e->q.hi;\n")]),
    ("10 the price is the lower bound", [(R, SET, "    e->request.c=e->q.lo;\n")]),
    ("11 both: a word too much", [(R, SET, "    width+=32;\n" + SET)]),
    ("12 the price is the left width", [(R, SET, "    e->request.c=x->width;\n")]),
    ("13 sub: the borrow stops at a word", [(N, "        carry=add ?", "        if (!add && i%32==31) carry=0; else\n        carry=add ?")]),
    ("S1 one bit more is asked for at the test", [(R, "    e->deficit.c=a1_short(r->o->construction,r->spent.c+e->request.c);\n    if (e->deficit.c) { e->state=CONSTRUCTION",
                                                      "    e->deficit.c=a1_short(r->o->construction,r->spent.c+e->request.c+1);\n    if (e->deficit.c) { ++e->request.c; e->state=CONSTRUCTION")]),
    ("S2 scan and helper: 33 bits count as 34", [(M, "*out = (n->count - 1) * 32 + bits;", "*out = (n->count - 1) * 32 + bits; if (*out==33) *out=34;"),
                                                (N, END, END.replace("add ? q->m+carry", "(add?q->m+carry:carry?1:width)==33 ? 34 : add ? q->m+carry"))]),
    ("S3 the lower bound in a work refusal", [(N, "q->lo=(a==b && a>1) ? m+1 : m;", "q->lo=m;")]),
    ("S4 a wrong low digit in the sum", [(N, "z->limbs[i]=(uint32_t)v;\n        carry=v>>32;", "z->limbs[i]=(uint32_t)v^(i==0 && v>3);\n        carry=v>>32;")]),
    ("S5 a read digit is written as 1", [(N, "a1_bit(ctx,pos,i,v);", "a1_bit(ctx,pos,i,1);")]),
    ("S6 length: one bit more", [(R, LENGTH, "    size_t width=bits(x->arity)+1;\n")]),
    ("S7 one more work in the price", [(N, "a+b+r+2*(m+1)+4*p,", "a+b+r+2*(m+1)+4*p+1,")]),
    ("S8 the block's width changes after the check", [(R, "    key *found=lookup(r,&b->n);\n", "    ++b->width;\n    key *found=lookup(r,&b->n);\n")]),
]
# PROPOSED. The range is known from the headers; the second measure reads whole words, writes nothing and keeps no record.
SECOND = '''/* PROPOSED. A second measure by whole words, on read-only operands. */
static size_t word(const m1_nat *n,size_t i) { return i<n->count?n->limbs[i]:0; }
static size_t second_width(bool add,const m1_nat *x,const m1_nat *y) {
    size_t n=x->count>y->count?x->count:y->count,top=0,k=0; uint64_t carry=0; uint32_t high=0;
    for (size_t i=0;i<n;++i) {
        uint64_t v=add?(uint64_t)word(x,i)+word(y,i)+carry:(uint64_t)word(x,i)-word(y,i)-carry;
        carry=add?v>>32:v>>63;
        if ((uint32_t)v) { top=i; high=(uint32_t)v; }
    }
    if (carry && !add) return 1;
    if (carry) { top=n; high=1; }
    for (;high;high>>=1) ++k;
    return 32*top+(k?k:1);
}
'''
ARITH, SHORT = "static bool arith(run *r,activation *f,event *e,key **reservation) {\n", "    e->deficit.c=a1_short(r->o->construction,r->spent.c+e->request.c);\n    if (e->deficit.c) { e->state=CONSTRUCTION; return true; }\n"
GUARDS = {None: [K.CHECK], "earlier": [K.CHECK],
          "guard": [(R, ARITH, SECOND + ARITH), (R, "    e->deficit.c=a1_short(r->o->construction,r->spent.c+e->request.c", '    if (width<e->q.lo || width>e->q.hi || e->request.c!=width || width!=second_width(add,&x->n,&y->n)) return fail(r,"digit width");\n    e->deficit.c=a1_short(r->o->construction,r->spent.c+e->request.c')],
          "length": [(R, FILLED, FILLED + '    if (m1_nat_width(&b->n,&b->width)!=NAT_OK || b->width!=e->request.c) return fail(r,"digit width");\n')]}[kind[0] if kind else None]

def starts():
    for n, raw in (x for g in (("E1", "E2") if kind == ["earlier"] else ("E3",)) for x in K.repository(repo, g)):
        if '"rules"' in raw.decode() or b"a3b" in raw: continue
        try: C.wire(raw, "ordinary"); C.build(raw).unlink(); ref = K.reference(exe, raw, "ordinary")
        except Exception: continue  # no image or no offer, as healthy.py counts them
        if not any(json.loads(x).get("event") in ("add", "sub", "length") for x in ref[1].splitlines()): continue
        yield "repo", raw
    if kind == ["earlier"]: return
    if kind == ["length"]:
        for n in (0, 1, 2, 3, 4, 8):
            s = {"l": ["length", "t"], "t": ["tuple", ["c%d" % i for i in range(n)]], **{"c%d" % i: ["literal", "x"] for i in range(n)}}
            yield "own", K.text(K.start({"x": 7}, s, "l", 10**9, 10**9))
        return
    p = [(0, 0), (1, 0), (1, 1), (2, 1), (3, 1), (5, 6), (6, 5), (4, 4)]
    for n in (32, 33, 64, 65, 96):
        v = 1 << n - 1; p += [(v, v), (v, 1), (2 * v - 1, 1), (v, v - 1)]
    for op in ("add", "sub"):
        for x, y in p:
            c = max(1, (x + y if op == "add" else max(0, x - y)).bit_length())
            for g in (10**9, c, c - 1): yield "own", K.text(K.pair(op, x, y, c=g))
            yield "own", K.text(K.pair(op, x, y, schedule=dict(selection=["d", "n0", 1], after="hold", cause="timer")))
ALL = list(starts()); WANT = {raw: K.reference(exe, raw, "ordinary") for _, raw in ALL}
print("runs:", dict(collections.Counter(s for s, _ in ALL)), flush=True)
def one(job):
    s, raw, edits = job
    p, q = C.build(raw, edits=tuple(edits)), C.build(raw, edits=tuple(edits) + tuple(GUARDS))
    w = C.wire(raw, "ordinary"); a, b, r = T.run(p, w), T.run(q, w), WANT[raw]; p.unlink(); q.unlink()
    end = lambda t: "same" if K.same(t, r) else "width" if "digit width" in t[2] else "fill" if t[0] == 2 else "silent"
    if end(b) != "same" and end(a) == "same": return s, end(a), "ONLY WITH THE CHECK"
    if end(b) in ("width", "fill") and not r[1].startswith(b[1]): return s, end(a), "late"
    return s, end(a), end(b)
def table(faults):
    with ThreadPoolExecutor(2) as pool:
        for name, edits in faults:
            n = collections.Counter(pool.map(one, [(s, raw, edits) for s, raw in ALL])); row = []
            for s in ("repo", "own"):
                a = {k: sum(v for (t, x, _), v in n.items() if t == s and x == k) for k in ("silent", "fill")}
                b = {k: sum(v for (t, x, y), v in n.items() if t == s and y == k) for k in ("width", "fill", "silent", "late", "ONLY WITH THE CHECK")}
                row.append("%s without: stream wrong %d, old fault %d; with: width %d, old fault %d, silent %d%s%s" % (s, a["silent"], a["fill"], b["width"], b["fill"], b["silent"], ", late %d" % b["late"] if b["late"] else "", ", ONLY WITH IT %d" % b["ONLY WITH THE CHECK"] if b["ONLY WITH THE CHECK"] else ""))
            print("%-46s | %s | %s" % (name, *row), flush=True)
table([("no fault", [])] + [x for x in FAULTS if kind != ["length"] or x[0][:2] == "S6"])
