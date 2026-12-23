"""A scratch meter of the live size A in the compiled runtime (texts edited in memory only), against the independent counter count.py.
python3 -B proto.py FIRST COUNT [PLANT]"""
import collections, json, os, random, re, subprocess, sys, tempfile, hashlib, threading
from pathlib import Path
HERE = Path(__file__).resolve().parent; W = HERE.parent; M2 = W.parent / "three/compiler/m2"
sys.path[:0] = [str(HERE), str(M2 / "machine"), str(M2)]
import a1_emit, a1_bundle, arms, calls
from count import count
from draw import draw
from note import document
PLACES = r'''static size_t places(const run *r,const activation *f) { size_t n=0; for (size_t i=0;i<r->im->capacity;++i) n+=r->im->tickets[i].box && r->im->tickets[i].activation==f->number; return n; }
'''
GW = int(os.environ.get('GW', 450))
P = "size_t a_values,a_calls,a_most,a_limit; bool a_tail;"
def sub(t, old, new, n=1):
    assert t.count(old) == n, (t.count(old), old); return t.replace(old, new)
METER = r'''
static bool alive(run *r,activation *f,event *e) {
    const node *s=r->im->nodes+e->i;
    size_t cells=!e->i?1:s->op==CALL && !r->a_tail?1+places(r,f)-s->arity:0,g=e->request.c+cells;
    if (!g) return true;
    size_t A=r->a_values+r->a_calls; bool ok=A+g<=r->a_limit;
    fprintf(stderr,"A %zu %s %zu %zu %zu %d\n",e->i,s->site,r->a_values,r->a_calls,g,ok);
    if (ok) { if (A+g>r->a_most) r->a_most=A+g; } else e->state=ALIVE;
    return ok;
}
'''
def edited(units, plant=None):
    u = {k: v.decode() if k.endswith((".c", ".h")) else v for k, v in units.items()}
    h = sub(u["a1.h"], "pair_t spent,latest,", P + " pair_t spent,latest,")
    u["a1.h"] = sub(h, "PAID,WORK,CONSTRUCTION,HOST,AFTER }", "PAID,WORK,CONSTRUCTION,HOST,AFTER,ALIVE }")
    t = u["m1_runtime.c"]
    t = sub(t, "    m1_nat_clear(&b->n);\n    live_freed();", "    if (!b->pool && b->state!=PRIVATE) r->a_values-=b->kind==A1_NATURAL?b->width:1+b->arity;\n    m1_nat_clear(&b->n);\n    live_freed();")
    t = sub(t, "/* A fresh block is private and", PLACES + "/* A fresh block is private and")
    t = sub(t, "/* The line of a stop under the full hold", METER + "/* The line of a stop under the full hold")
    t = sub(t, "    r->fallback.length=0;\n", "    if (!e->before && !alive(r,f,e)) return true;\n    r->fallback.length=0;\n")
    t = sub(t, "#define STOPPED(e) ((e)->state==HOST)", "#define STOPPED(e) ((e)->state==HOST || (e)->state==ALIVE)")
    t = sub(t, "if ((s->op==CALL || HOLDS(r,i)) && !prepare_stop(r,f,&e)) goto cancel;", "r->a_tail=tail; if ((s->op==CALL || !i || HOLDS(r,i)) && !prepare_stop(r,f,&e)) goto cancel;")
    t = sub(t, "if (deep) { e.state=HOST;", "if (deep && e.state!=ALIVE) { e.state=HOST;")
    t = sub(t, "    r->spent.w+=e->request.w;", "    r->a_values+=e->request.c; if (!e->i) r->a_calls=1; if (r->im->nodes[e->i].op==CALL && !r->a_tail) r->a_calls+=1+places(r,f)-r->im->nodes[e->i].arity;\n    r->spent.w+=e->request.w;")
    t = sub(t, "    (void)landing(r,f->caller,s);\n    if (r->fault) return false;", "    r->a_calls-=1+places(r,f->caller);\n    (void)landing(r,f->caller,s);\n    if (r->fault) return false;")
    t = sub(t, "(e.state!=WORK || s->op!=CALL", "((e.state!=WORK && e.state!=ALIVE) || s->op!=CALL")
    t = sub(t, "    r.result=im->projection;\n", '    r.result=im->projection; r.a_limit=getenv("LOOM_L")?strtoull(getenv("LOOM_L"),NULL,10):SIZE_MAX;\n')
    t = sub(t, "    close_run(&r); /*", '    fprintf(stderr,"M %zu\\n",r.a_most); close_run(&r); fprintf(stderr,"Z %zu\\n",r.a_values); /*')
    u["m1_runtime.c"] = t
    q = u["m1_records.c"]
    q = sub(q, '    return state==WORK?"work":"construction";\n#endif', '    return state==ALIVE?"live":state==WORK?"work":"construction";\n#endif')
    q = sub(q, 'if (e->state==WORK || e->state==CONSTRUCTION) { P("]"); return; }', 'if (e->state==WORK || e->state==CONSTRUCTION || e->state==ALIVE) { P("]"); return; }')
    q = sub(q, '    P("},{\\"pair\\":");\n    if (A1_ARITHMETIC(e)) {', '    if (e->state==ALIVE && !A1_ARITHMETIC(e)) { P("}]"); return; }\n    P("},{\\"pair\\":");\n    if (A1_ARITHMETIC(e)) {')
    q = sub(q, '        P(",{\\"pair\\":"); amount(l,e->request,false); P(",\\"phase\\":\\"FullHold', '        if (e->state==ALIVE) { P(",{\\"pair\\":"); pair(l,e->request.w,0); P(",\\"phase\\":\\"Release\\"}]"); return; }\n        P(",{\\"pair\\":"); amount(l,e->request,false); P(",\\"phase\\":\\"FullHold')
    q = sub(q, 'pair(l,e->request.w,0); if (e->state!=CONSTRUCTION) P(","); }\n        if (e->state!=CONSTRUCTION)', 'pair(l,e->request.w,0); if (e->state!=CONSTRUCTION && e->state!=ALIVE) P(","); }\n        if (e->state!=CONSTRUCTION && e->state!=ALIVE)')
    q = sub(q, '    if (e->state==CONSTRUCTION) pair(l,e->request.w,0);', '    if (e->state==CONSTRUCTION || e->state==ALIVE && A1_ARITHMETIC(e)) pair(l,e->request.w,0);')
    q = sub(q, 'e->state==CONSTRUCTION?"ConstructionCheck":"HostStop"', 'e->state==CONSTRUCTION?"ConstructionCheck":e->state==ALIVE?"LiveCheck":"HostStop"')
    u["m1_records.c"] = q
    if plant:
        f, a, b = PLANTS[plant]
        if plant == "late":   # the first parameter that is released by a jump or return stays one release longer
            m = re.search(r"(if\(!a1_release\(r,&f,\d+,false\)\) return false;\n)(if\(!a1_step\(r,&f,\d+\)\) goto stop;\n)", u[f]); T_[bool(m)] += 1
            if m: u[f] = u[f].replace(m[0], m[2] + m[1], 1)
        elif plant == "early": # a parameter goes before the last operation
            pass
        else: u[f] = sub(u[f], a, b)
    return {k: v.encode() if isinstance(v, str) else v for k, v in u.items()}
R = "m1_runtime.c"
PLANTS = dict(
    case=(R, "b->width:1+b->arity;", "b->width:b->kind==A1_CASE?1:1+b->arity;"),
    parts=(R, "r->a_values+=e->request.c;", "r->a_values+=e->divided?3:e->request.c;"),
    tail=(R, "s->op==CALL && !r->a_tail?1+places(r,f)-s->arity:0", "s->op==CALL?1+places(r,f)-s->arity:0"),
    arguments=(R, "s->op==CALL && !r->a_tail?1+places(r,f)-s->arity:0", "s->op==CALL && !r->a_tail?1+places(r,f):0"),
    late=("program.c", None, None), early=("program.c", None, None))
T_ = collections.Counter()
OBJ = W / "obj"; OBJ.mkdir(exist_ok=True)
FLAGS = ["-std=c11", "-O0", "-fno-inline", "-w", "-I", str(W / "shim")]
def obj(units, name):
    key = hashlib.sha256(units[name] + b"".join(units[h] for h in sorted(units) if h.endswith(".h"))).hexdigest()[:20]; o = OBJ / (key + ".o")
    if not o.exists():
        d = Path(tempfile.mkdtemp(dir=OBJ)); [(d / n).write_bytes(b) for n, b in units.items() if n == name or n.endswith(".h")]
        subprocess.run(["gcc", *FLAGS, "-c", name, "-o", "u.o"], cwd=d, check=True); os.replace(d / "u.o", o); [p.unlink() for p in d.iterdir()]; d.rmdir()
    return o
raw = lambda d: a1_emit.written(d)
def image(d, plant=None, edit=True):
    units, _ = a1_bundle.bundle(raw(d), "production", None, 0)
    units = edited(units, plant) if edit else units
    os_ = [obj(units, n) for n in sorted(units) if n.endswith(".c")]; out = Path(tempfile.mkdtemp(dir=OBJ)) / "x"
    subprocess.run(["gcc", *map(str, os_), str(shim()), "-o", str(out)], check=True); return out
def shim():
    o = OBJ / "shim.o"
    if not o.exists(): subprocess.run(["gcc", *FLAGS, "-c", str(W / "shim/shim.c"), "-o", str(o)], check=True)
    return o
def run(img, d, L=None):
    wire = a1_emit.prepare(raw(d), "ordinary")[1]; rr, rw = os.pipe(); lr, lw = os.pipe()
    env = {"PATH": "/usr/bin", "LOOM_M1_READY": str(rw), "LOOM_M2_LIVE": str(lw), "LOOM_M2_CHALLENGE": "0" * 32, **({} if L is None else {"LOOM_L": str(L)})}
    p = subprocess.run([str(img)], input=wire, capture_output=True, pass_fds=(rw, lw), timeout=50, env=env); os.close(rw); os.close(lw); live = os.read(lr, 8192); os.close(rr); os.close(lr)
    e = p.stderr.decode().splitlines(); rows = [json.loads(l) for l in p.stdout.splitlines()]
    return dict(code=p.returncode, checks=[[x.split()[2], *map(int, x.split()[3:6]), x.split()[6] == "1"] for x in e if x.startswith("A ")], nodes=[int(x.split()[1]) for x in e if x.startswith("A ")],
                most=[int(x[2:]) for x in e if x[:2] == "M "], left=[int(x[2:]) for x in e if x[:2] == "Z "], err=[x for x in e if x[:2] not in ("A ", "M ", "Z ")], rows=rows, live=json.loads(live) if live else {}, out=p.stdout)
def kept(definitions, nodes, i):
    "how many places the call at node i keeps, from the tree alone"
    n = len(definitions[nodes[i].definition].parameters)
    while nodes[i].parent:
        p, k = nodes[nodes[i].parent], nodes[i].position
        n += (k > 1) if p.op == "let" else len(arms.bound(p, k - 1 - arms.first(p.op))) if p.op in arms.PARTING and k > arms.first(p.op) else 0 if p.op in arms.PARTING else k - 1
        i = nodes[i].parent
    return n
def main():
    first, n = int(sys.argv[1]), int(sys.argv[2]); plant = sys.argv[3] if len(sys.argv) > 3 else None
    T = collections.Counter(); bad = []
    for seed in range(first, first + n):
        r = random.Random(seed); defs, x = draw(seed); big = 10**5; d4 = document(defs, x, {'W': GW, 'C': big, 'L': big}, 'a4-live', None)
        d = {**d4, 'grant': {'W': GW, 'C': big}, 'context': {**d4['context'], 'descriptors': {**d4['context']['descriptors'], 'profile': 'a4-pair'}}}
        try: tree = calls.lowered(raw(d)); img = image(d, plant)
        except ValueError as e: T['refused: ' + str(e)[:50]] += 1; continue
        try:
            for L in (big, 'most', 'most-1', 'random'):
                if L == big: m = count(d4); most = m.largest; use = big
                else:
                    use = {'most': most, 'most-1': most - 1, 'random': r.randint(0, most)}[L]
                    if use < 0: continue
                    m = count({**d4, 'grant': {'W': GW, 'C': big, 'L': use}})
                g = run(img, d, use); T['runs'] += 1; last = g['rows'][-1] if g['rows'] else {}
                deep = b'"stack guard"' in g['out']; T['stack guard'] += deep
                mc = m.checks[:len(g['checks'])] if deep else m.checks
                axis = last.get('projection', {}).get('stop', {}).get('axis')
                why = [w for w, t in (('checks', g['checks'] != mc), ('largest', not deep and g['most'] != [m.largest]), ('left over', g['left'] != [0]), ('exit', g['code'] != 0),
                      ('blocks', g['live'].get('blocks_allocated') != g['live'].get('blocks_freed') or g['live'].get('evidence') != 'ok' or g['live'].get('held_before_close') != 0),
                      ('end', not deep and {'live': 'live', 'work': 'work', 'construction': 'construction'}.get(m.end) != axis),
                      ('static', any(b.op == 'call' and i not in arms.tail_calls(b.definition, tree[0][b.definition], tree[1]) and c[3] != 1 + kept(tree[0], tree[1], i) for i, c in zip(g['nodes'], g['checks']) for b in [tree[1][i]]))) if t]
                T['checks'] += len(mc); T['end ' + m.end] += 1; T['call checks'] += sum(tree[1][i].op == 'call' for i in g['nodes'])
                if why:
                    bad.append((seed, L, why, m.end, g['err'][:2]))
                    if len(bad) < 4: print(bad[-1], next(((a, b) for a, b in zip(g['checks'], mc) if a != b), (len(g['checks']), len(mc))))
        finally: img.unlink(); img.parent.rmdir()
    print(dict(T), dict(T_)); print('bad', len(bad), collections.Counter(w for b in bad for w in b[2]))
if __name__ == "__main__":
    threading.stack_size(512 << 20); sys.setrecursionlimit(10**6); t = threading.Thread(target=main); t.start(); t.join()
