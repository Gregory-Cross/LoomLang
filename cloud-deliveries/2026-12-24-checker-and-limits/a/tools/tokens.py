"""python3 tokens.py CHECKER.py NAME... : in bases/NAME.c every token is replaced by every other token of its kind that occurs in the text. Kinds: string, number, word, sign.
Each yes is put into a class by the place it stands in. Yeses in the four functions of diagnostic names are counted; every seventh of them, and every other yes, is compiled and run."""
import collections, json, sys, time, os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import probe
ck = probe.load(sys.argv[1]); base = probe.load("checker0.py")   # its lexer cuts the text, whichever checker is asked
# Faster, same answers: the lexer's work on fixed templates is kept, and for a changed string, number or word the words of the whole text are kept but
# for that one, since such a token can't grow together with its neighbours. Every yes is asked again with the file as it is.
import functools
slow = probe.load(sys.argv[1]); ck.tokens = functools.lru_cache(None)(ck.tokens); cut = ck.cut; ready = [None]
ck.cut = lambda raw: ready[0] if raw is FAST else cut(raw)
FAST = b"kept words"
def kind(w): return "string" if w[:1] == b'"' else "number" if w[:1].isdigit() else "word" if w[:1].isalpha() or w[:1] == b"_" else "sign"
def setup(n):
    raw = Path("bases/%s.json" % n).read_bytes(); c = Path("bases/%s.c" % n).read_bytes(); spans = []; i = 0
    while i < len(c):
        m = base.TOKEN.match(c, i); i = m.end()
        if m.lastgroup == "word": spans.append(m.span())
    pools = collections.defaultdict(set)
    for a, b in spans: pools[kind(c[a:b])].add(c[a:b])
    return raw, json.loads(raw), c, spans, {k: sorted(v) for k, v in pools.items()}
def part(job):
    n, k, of = job; raw, d, c, spans, pools = setup(n); tried = capped = 0; yes = []; diag = c.index(b"const char *a1_empty(")
    kept = cut(c)
    for j in range(k, len(spans), of):
        a, b = spans[j]
        for w in pools[kind(c[a:b])]:
            if w == c[a:b]: continue
            tried += 1; t = c[:a] + w + c[b:]
            if kind(w) != "sign": ready[0] = kept[:j] + [ck.Word(w, kept[j].line)] + kept[j + 1:]
            ok, said = ck.examine(FAST if kind(w) != "sign" else t, d, "ordinary", 3000)
            capped += not ok and b"instruction budget" in said          # a changed loop can go on for minutes: 3,000 steps here, and each such no is counted
            if ok and slow.examine(t, d, "ordinary")[0]:
                line = c[c.rfind(b"\n", 0, a) + 1:c.find(b"\n", a)].decode(); yes.append((a > diag, kind(w), line[:60], c[a:b].decode(), w.decode(), t))
    return n, tried, capped, yes
def judge(x):
    n, t = x
    try: return probe.probe(ck, Path("bases/%s.json" % n).read_bytes(), t)
    except Exception as e: return "ERR", [repr(e)]
if __name__ == "__main__":
    t0 = time.time(); names = sys.argv[2:]; tried = collections.Counter(); cut_off = collections.Counter(); got = collections.defaultdict(list)
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "4"))) as pool:
        for n, k, z, y in pool.map(part, [(n, k, 16) for n in names for k in range(16)]): tried[n] += k; cut_off[n] += z; got[n] += y
        for n in names:
            run = [y for y in got[n] if not y[0]] + [y for y in got[n] if y[0]][::7]; res = list(pool.map(judge, [(n, y[5]) for y in run]))
            c = collections.Counter(r[0] for r in res)
            print(n, "tried", tried[n], "over 3,000 steps", cut_off[n], "yes", len(got[n]), "in diagnostics", sum(y[0] for y in got[n]), "elsewhere", sum(not y[0] for y in got[n]), "run", len(run), dict(c), flush=True)
            for y, r in zip(run, res):
                if not y[0] or r[0] != "FINE": print("   ", r[0], y[1], y[3], "->", y[4], "|", y[2], "|", r[1][0][:140] if r[0] != "FINE" else "")
    print("%.0f s" % (time.time() - t0))
