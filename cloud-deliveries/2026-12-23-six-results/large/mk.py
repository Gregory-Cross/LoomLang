"""mk.py LAB OUT: write the contributor's starts as files, from their own generators (read first, then imported).
LAB/inputs/dot-deliveries/{0423,0419} and LAB/delivery/{stream,larger}.py are copies of the deliveries. Compares every document digest with their tables."""
import sys, json, hashlib, pathlib
lab, out = map(pathlib.Path, sys.argv[1:3]); out.mkdir(exist_ok=True)
sys.dont_write_bytecode = True; sys.path.insert(0, str(lab/'delivery'))
import stream as s, larger as g
rows = {}
for f in sys.argv[3:]:
    for l in open(f):
        r = json.loads(l)
        if 'record_sha256' in r: rows[r['key']] = r
n = bad = 0
def put(key, raw):
    global n, bad
    n += 1; h = hashlib.sha256(raw).hexdigest(); w = rows.get(key)
    if w and w['doc_sha256'] != h: bad += 1; print('DIFFERENT', key)
    if not w: print('no row in their table:', key, len(raw), h[:16])
    (out/(key+'.json')).write_bytes(raw)
for k, d, raw, m, src in list(s.a_cases())+list(s.b_cases()): put(k, raw)
for k in ('larger-W4col5-354', 'larger-square41', 'larger-sylvester64', 'larger-S6-481'): put(k, g.build_candidate(k)[1])
print('documents', n, 'digest differs from their table', bad)
