"""Adds one start to edition 3's second set, with its twin.   python3 -B gap.py TREE EVALUATOR LOOM-E3 SET-FOLDER
The record is that of ev4 and of writer, two programs written from the page of edition 4, with the profile's name turned back:
a read has no digits, so the two editions write the same line. The evaluator and contrib/evaluator-rust must agree."""
import base64, copy, hashlib, json, lzma, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
tree, ev, rust, tools = map(Path, sys.argv[1:]); sys.path.insert(0, str(tools)); import second
D = tree / 'compiler/m2/development'; P = D / 'e3_gaps.json'; Q = D / 'e3_gaps.py'; NAME = 'commit-lacks-work-local'; OBS = ('ordinary', 'linked-exact')
old = P.read_bytes().decode(); d = json.loads(old); names = [r['start']['start'] for r in d['rows']]; assert NAME not in names
row = copy.deepcopy(d['rows'][names.index('before-lacks-work-local')]); s = row['start']
row['why'] = 'a read lacks one unit of work, and a stop is planned after its commit: it is refused and pays nothing'
s['start'] = NAME; s['context']['schedule']['after'] = 'commit'
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')); raw = json.dumps(s, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
packed = lzma.decompress(base64.b64decode(d['records'])); rec = json.loads(packed)
for o in OBS:
    page = {f(raw.decode().replace('a3b-pair', 'a4-pair') + '\n', o) for f in second.SOURCES.values()}; assert len(page) == 1; (code, text), = page; text = text.replace('a4-pair', 'a3b-pair').encode()
    p = subprocess.run([str(ev), 'E3/' + NAME, o, 'program-stdin', str(len(raw))], input=raw, capture_output=True); assert (p.returncode, p.stdout, code) == (0, text, 0)
    row[o] = [0, hashlib.sha256(text).hexdigest()]; rec.append([NAME, o, text.decode()])
r = subprocess.run([str(rust)], input=raw + b'\n', capture_output=True); print('rust:', r.stdout.decode().strip()[:400], r.stderr.decode()[:200])
assert lzma.decompress(lzma.compress(packed)) == packed and json.loads(packed) == rec[:-2]
lines = old.split('\n'); at = next(i for i, l in enumerate(lines) if l.startswith('],')); lines[at-1] += ','; lines.insert(at, dump(row))
k = next(i for i, l in enumerate(lines) if l.startswith('"records":')); had = base64.b64encode(lzma.compress(json.dumps(json.loads(packed), ensure_ascii=False).encode(), preset=9 | lzma.PRESET_EXTREME)).decode()
lines[k] = '"records":"%s"' % base64.b64encode(lzma.compress(json.dumps(rec, ensure_ascii=False).encode(), preset=9 | lzma.PRESET_EXTREME)).decode() + lines[k].split('"')[4]
P.write_bytes('\n'.join(lines).encode()); json.loads(P.read_bytes())
t = Q.read_bytes().decode(); a = '    ("the stop under the hold comes before the check of construction, sum and difference",'
assert t.count(a) == 1
t = t.replace(a, '    ("the stop after the commit comes before the check of work", [(RUNTIME, "if (e.state==PAID && due(r,i,\\"commit\\"))", "if ((e.state==PAID || e.state==WORK) && due(r,i,\\"commit\\"))")], ("commit-lacks-work-local",)),\n' + a)
Q.write_bytes(t.encode()); print(row['ordinary'], row['linked-exact'])
