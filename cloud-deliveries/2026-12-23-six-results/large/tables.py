"""tables.py DIR0423 DIR0426: finite checks of the tables, the sample archive and the bindings (only reads)."""
import sys, json, hashlib, base64, lzma, tarfile, io, pathlib
A, B = map(pathlib.Path, sys.argv[1:3]); J = lambda p: [json.loads(l) for l in open(p)]
sha = lambda b: hashlib.sha256(b).hexdigest()
R, G = J(B/'RUNS.jsonl'), J(B/'LARGER-RUNS.jsonl')
print('runs', len(R), {s: sum(r['status'] == s for r in R) for s in {r['status'] for r in R}}, 'larger', len(G), [r['status'] for r in G])
s1, s2 = (sum(r['record_bytes'] for r in X) for X in (R, G)); print('bytes', s1, s2, s1+s2)
print('images', {r['binary_sha256'][:8] for r in R+G}, 'positives among the 46 of 0423:', sum(r['key'].startswith('0423') and r['result'] == 1 for r in R))
print('events = paid', all(r['E'] == r['private_event_lines'] for r in R+G), 'price = model', all((r['W'], r['C'], r['E']) == tuple(r['expected'][k] for k in 'WCE') for r in R+G))
rss = sorted(r['peak_rss_kib'] for r in R+G); print('peak_rss_kib: smallest', rss[0], '; in [76000, 81000]:', sum(76000 <= x <= 81000 for x in rss), 'of', len(rss), '; records of those from', min(r['record_bytes'] for r in R if r['peak_rss_kib'] < 81000), 'to', max(r['record_bytes'] for r in R if r['peak_rss_kib'] < 81000), 'bytes')
S = json.load(open(B/'SAMPLE-ARCHIVE.json')); x = b''
for p in S['parts']: b = (B/p['path']).read_bytes(); assert sha(b) == p['sha256']; x += b
x = base64.b64decode(x); assert sha(x) == S['xz_sha256']; t = lzma.decompress(x); assert sha(t) == S['tar_sha256']
T = tarfile.open(fileobj=io.BytesIO(t)); ok = 0
for m in S['members']: b = T.extractfile(m['path']).read(); assert (len(b), sha(b)) == (m['bytes'], m['sha256']); ok += 1
print('sample members verified', ok, 'of', len(T.getnames()))
for d in (A, B):
    o = json.load(open(d/'OUTPUT_BINDINGS.json')); f = o.get('files', o.get('outputs', o)); f = f if isinstance(f, list) else [dict(path=k, **(v if isinstance(v, dict) else {'sha256': v})) for k, v in f.items() if k.endswith(('.md', '.py', '.json', '.jsonl', '.log', '.b64', '.ml', '.sh', '.utc'))]
    print(d.name, 'bindings', len(f), 'bad', [e['path'] for e in f if sha((d/e['path']).read_bytes()) != e['sha256']])
U = [r for r in J(A/'SUPPLEMENT.jsonl') if r['key'].startswith('partition')]
print('square in chunks: W', sum(r['W'] for r in U), 'C', sum(r['C'] for r in U), 'E', sum(r['E'] for r in U), 'bytes', sum(r['record_bytes'] for r in U), 'objects', len({r['object_sha256'] for r in U}), [r['key'] for r in U])
