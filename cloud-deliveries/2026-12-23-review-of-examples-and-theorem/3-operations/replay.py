"""Replay of selected ledger rows of 0323 on a freshly built patched evaluator.
usage: replay.py EXE [plant]   Selection (EXPECTED.md): first byte of SHA-256(key) mod 10 = 3.
plant = price | operand | byte : one fault for each, to see the comparison fail."""
import sys, os, json, hashlib, subprocess, resource, tempfile, collections, time
import starts as S, oracle as O
exe, plant = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
LIMIT = 134217729
def child():
    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30)); resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT, LIMIT)); resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
def run(doc, name, observer):
    with tempfile.TemporaryFile(dir=os.environ.get('TMP3')) as f:
        try: code = subprocess.run([exe, name, observer, 'program-stdin', str(len(doc))], input=doc, stdout=f, stderr=subprocess.DEVNULL, preexec_fn=child, timeout=60).returncode
        except subprocess.TimeoutExpired: code = 'timeout'
        f.seek(0); h = hashlib.sha256(); W = C = E = n = 0; last = None; proj = None; size = 0
        for line in f:
            h.update(line); n += 1; size += len(line)
            if not line.endswith(b'\n'): break
            d = json.loads(line)
            if d.get('kind') == 'private-event' and d.get('phase') == 'Commit':
                w, c = d['event_debit']; W += w; C += c; E += 1; last = d['committed_pair']
                assert last == [W, C] and d['committed_prefix_after'] == E and d['terminal']['commit']['commit_ordinal'] == E
            if d.get('kind') == 'public-projection': assert proj is None; proj = d['projection']
    return dict(exit=code, sha=h.hexdigest(), bytes=size, lines=n, price=[W, C, E], projection=proj)
b = S.bank(); led = S.rows(S.D23, 'PATCHED-RUNS-*.jsonl')
plan = {(r['kind'], r['key'], r['observer']): r['sha256'] for r in S.rows(S.D23, 'PLAN-*.jsonl')}      # rows not launched have no doc_sha
sel = [r for r in led if hashlib.sha256(r['key'].encode()).digest()[0] % 10 == 3]
c = collections.Counter(); bad = []; t0 = time.time(); kinds = collections.Counter(); out = open(os.environ['LOG'], 'w') if 'LOG' in os.environ else None
print('ledger rows', len(led), 'selected', len(sel))
for i, r in enumerate(sel):
    doc = S.document(r['kind'], r['key'], b)
    if S.sha(doc) != r.get('doc_sha', plan[r['kind'], r['key'], r['observer']]): c['document differs'] += 1; bad.append((r['key'], 'document')); continue
    c['document equals the ledger hash'] += 1
    if plant and (i % 10 or r['outcome'] != 'return'): continue
    d = json.loads(doc); want = [*r['paid'], r['events']] if r.get('paid') else None
    if plant == 'operand':
        k = next((k for k in d['pool'] if k.startswith(('pnew', 'v')) and type(d['pool'][k]) is int), None)
        if k: d['pool'][k] += 1 + max(v for v in d['pool'].values() if type(v) is int)
        doc = S.dump(d)
    if plant == 'price': want[0] += 1
    x = run(doc, d['batch'] + '/' + d['start'], r['observer'])
    if plant == 'byte': x['sha'] = hashlib.sha256(b'x').hexdigest()
    if r['outcome'] != 'return':
        same = x['sha'] == r['stdout_sha'] if r.get('stdout_sha') and r['stdout_bytes'] else None
        c[f"ledger {r['outcome']}: my exit {x['exit']}, projection {'yes' if x['projection'] else 'no'}, same bytes {same}"] += 1
        if x['projection']:                               # the author has no run of it; judge by the oracle and the predicted price
            ok = str(x['projection'].get('result')) == O.answer(r['kind'], S.payload(b[r['kind'], r['key']])) and x['price'] == r['expected_price']
            c[f'  such a run agrees with oracle and predicted price: {ok}'] += 1
        rec = (r['kind'], r['key'], r['outcome'], x); 
        if out: out.write(json.dumps(rec) + '\n')
        print('   ', r['kind'], r['key'], r['outcome'], x['exit'], x['bytes'], x['price'], r.get('expected_price')); continue
    res = x['projection'] and x['projection'].get('result')
    # a natural result is a JSON number in the projection, the oracle prints text
    tests = dict(exit=x['exit'] == 0, result=res == r['actual'], projection=x['projection'] == r['projection'], price=x['price'] == want, bytes=x['sha'] == r['stdout_sha'])
    if r['card'] == 316 and r['kind'] != 'primitive': tests['oracle'] = str(res) == O.answer(r['kind'], S.payload(b[r['kind'], r['key']])); c['compared with own oracle'] += 1
    f = [k for k, v in tests.items() if not v]; c['run, matched' if not f else 'run, MISMATCH ' + '+'.join(f)] += 1; kinds[r['kind'], r['observer'], not f] += 1
    if f: bad.append((r['kind'], r['key'], f))
    if out: out.write(json.dumps((r['kind'], r['key'], tests, x)) + '\n')
for k, v in c.items(): print(k, v)
print(dict(kinds)); print('mismatches', len(bad), bad[:3]); print('seconds', round(time.time() - t0))
