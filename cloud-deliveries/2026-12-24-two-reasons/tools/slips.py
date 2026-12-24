"""A mistaken evaluator for each new key: two tests exchanged, at one kind of event only.
python3 -B tools/slips.py SET-FOLDER STARTS.jsonl     (SET-FOLDER: the maker's folder `set` of edition-four-final)
The evaluator is ev4.py, written from the page alone, with its method `event` wrapped. The old documents run are those of the
843 that plan a stop: without a planned stop the wrapped method is the right one. A slip must change nothing in any old document
and must change the record of its own new document. Last the right evaluator must give every stored record."""
import copy, hashlib, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0); sys.setrecursionlimit(100000)
SET, STARTS = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); sys.path.insert(0, str(SET / 'second'))
import ev4, check4
ev4.use('c12')
GROUP = {'entry': 'read', 'literal': 'read', 'local': 'read', 'call': 'call', 'tuple': 'formation', 'case': 'formation', 'compare': 'compare', 'add': 'sum', 'sub': 'sum'}
def group(name, plan):
    if plan.primitive and plan.primitive[1] == 'admitted-none' or name == 'length' and plan.kind == 'work': return 'wrong kind'
    if name == 'get': return 'get'
    if name in GROUP: return GROUP[name]
    if name == 'length': return name
    if plan.w is None: return 'certified'
    if name == 'divmod' and plan.kind == 'sized': return 'funded'
    if plan.kind == 'paired': return 'paired of the seven'
    return 'far' if plan.size is None else 'sized of the seven'
class Slip(ev4.Machine):
    slip = None
    def event(s, name, d, occ, act, source, make):
        sch, W, C = s.schedule, *s.left
        if not (sch and sch['selection'] == [d, occ, s.visits.get((d, occ), 0) + 1]): return super().event(name, d, occ, act, source, make)
        k = s.k if hasattr(s, 'k') else None
        plan = make(W); g = group(name, plan); w = plan.w; c = 0 if w is None else plan.c() if plan.kind == 'sized' else plan.c
        lack = 'work' if w is None or w > W else 'construction' if c > C else None
        nofit = False
        if name == 'call' and 'rules' in s.definitions[s.node_target(d, occ)]: nofit = not s.fits(s.node_target(d, occ))
        g0, stop, why = s.slip; after = {'before': 'before-quote'}.get(stop, stop)
        hit = g == g0 and sch['after'] == after and (why == lack or why == 'any' and lack or why == 'no-rule' and nofit and not lack)
        if not hit: return super().event(name, d, occ, act, source, make)
        if stop == 'before' or why == 'no-rule':                    # the refusal, or the rules, are looked at before the stop
            s.schedule = None
            try: return super().event(name, d, occ, act, source, make)
            finally: s.schedule = sch
        big = [max(W, w if w is not None else W + 1), max(C, c)]       # the stop is looked at before the balance: it goes on with what it doesn't have
        if w is None: plan.w = big[0]; plan.c = lambda: 0; plan.size = None; plan.stage = lambda: ({}, s.none_value())
        s.left = big; return super().event(name, d, occ, act, source, lambda _: plan)
    def none_value(s): return next(iter(s.pool.values())) if isinstance(getattr(s, 'pool', None), dict) else ev4.Nat('x', 0)
    def node_target(s, d, occ): return s.definitions[d]['sites'][occ][1]
    def call(s, d, occ, node, act, got): s.got = got; return super().call(d, occ, node, act, got)
    def fits(s, f): return any(s.match(f, i, r, s.got, 0)[3] is None for i, r in enumerate(s.definitions[f]['rules']))
def record(line, obs, slip):
    if check4.check(line, obs) is not None and slip is None: return ev4.judge(line, obs)[1]
    out = []; M = ev4.Machine if slip is None else type('S', (Slip,), {'slip': slip})
    def go(): M(json.loads(line), obs, out.append).run()
    try: ev4.big_stack(go)
    except Exception as e: return 'broke off: ' + repr(e)
    return ''.join(x + '\n' for x in out)
T = STARTS.parent; OBS = ('ordinary', 'linked-exact')
def load():
    want = {}
    for l in (T / 'expected.tsv').read_text().splitlines()[1:]:
        r = l.split('\t'); want[r[0], r[1]] = int(r[2]), r[-1]
    return [(json.loads(l)['start'], l) for l in STARTS.read_text().split('\n') if '"after":"' in l], want
SLIPS = [(g, st, why) for g, pairs in {
    'read': 'hold-work commit-work', 'call': ' '.join(f'{a}-{b}' for a in ('before', 'hold', 'commit') for b in ('work', 'no-rule')),
    'formation': 'before-any hold-work commit-work commit-construction', 'length': 'before-any hold-work hold-construction commit-work commit-construction',
    'get': 'before-work hold-work commit-work', 'compare': 'before-any hold-work hold-construction commit-work commit-construction',
    'sum': 'before-any hold-work commit-work commit-construction', 'sized of the seven': 'before-any hold-construction commit-work',
    'funded': 'before-any hold-work hold-construction commit-work commit-construction', 'paired of the seven': 'before-any hold-construction commit-work commit-construction',
    'far': 'before-any hold-work hold-construction commit-work commit-construction', 'certified': 'before-work hold-work commit-work', 'wrong kind': 'before-work hold-work commit-work'}.items()
    for st, _, why in (p.partition('-') for p in pairs.split())]
def one(slip):
    docs, want = load(); new, old = [], []
    for n, l in docs:
        for o in OBS:
            if want[n, o][0]: continue
            if hashlib.sha256(record(l, o, slip).encode()).hexdigest() != want[n, o][1]: (new if n.startswith('meets-') else old).append(n)
    return slip, sorted(set(new)), sorted(set(old))
if __name__ == '__main__':
    bad = 0; seen = set()
    with ProcessPoolExecutor(4) as ex:
        for slip, new, old in ex.map(one, [None] + SLIPS):
            if slip is None: ok = not new and not old
            else: ok = len(new) == 1 and not old; seen |= set(new)
            bad += not ok; print('ok ' if ok else 'BAD', slip and ' '.join(slip) or 'the right evaluator', '| old set:', old or 'misses it', '| new:', new, flush=True)
    docs = [n for n, _ in load()[0] if n.startswith('meets-')]
    print(len(SLIPS), 'slips,', bad, 'bad; new documents', len(docs), 'that no slip needs:', sorted(set(docs) - seen)); sys.exit(bool(bad))
