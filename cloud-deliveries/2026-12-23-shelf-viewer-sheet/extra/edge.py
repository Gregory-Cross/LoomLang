"""edge.py AUTHORDIR EVALUATOR RECDIR: smallest cases the text of SR1 leaves open or its code refuses."""
import sys, json, subprocess, random, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = [sys.argv[1], str(Path(__file__).parent)]
import encode as A, decode as D, sr1own as O
rec = Path(sys.argv[3])
def tr(f):
    try: return f()
    except Exception as e: return type(e).__name__ + ': ' + str(e)[:60]
b = b'"\\\n"'
print('1 start', b, 'author', A.head(b)[2], 'any-byte escape', O.head(b)[2])
print('  start', b'"ab\\"', 'both', A.head(b'"ab\\"')[2], O.head(b'"ab\\"')[2])
r = random.Random(1); bad = 0
for _ in range(20000):
    s = bytes(r.choice(b'"\\\nab') for _ in range(r.randrange(9)))
    assert A.head(s) == ['SR1', O.B(s), sorted({O.B(t) for t in O.scan(s, False) if len(t) >= 4})]
    bad += A.head(s) != O.head(s)
print('  20000 random starts: equal to the reading "backslash LF ends the try" always; to the other reading not in', bad)
n = 0
for d in (65535, 65536, 65537, 65538):      # distance edge, and longest copy
    core = bytes(range(33, 93)).replace(b'"', b'~'); raw = core + r.randbytes(d - 60).replace(b'\n', b'n') + core + b'\n'
    h = A.head(None); s = A.line(raw, h); assert s == O.enc(raw, h) and D.decode(s, h) == raw
    assert (d == 65537) <= (O.enc(raw, h, DIST=65537) != s) and (d == 65536) <= (O.enc(raw, h, DIST=65535) != s)   # both planted limits show
    print('2 distance', d, 'last tokens', [x for x in json.loads(s)[1] if x[0] == 'b'][-1:] if json.loads(s)[0] == 'c' else 'raw')
for m in (65534, 65535, 65536, 65543, 65544):
    raw = b'x' * (m + 1) + b'\n'; s = A.line(raw, h); assert s == O.enc(raw, h) and D.decode(s, h) == raw; print('  run', m + 1, s[:60])
for _ in range(3000):
    st = b'{"' + b'":"'.join(bytes(r.choice(b'ab') for _ in range(r.randrange(1, 12))) for _ in range(4)) + b'"}'
    h = A.head(st); raw = bytes(r.choice(b'ab":') for _ in range(r.randrange(80))) + st[:r.randrange(len(st))] + b'\n'
    s = A.line(raw, h); assert s == O.enc(raw, h) and D.decode(s, h) == raw; n += 1
print('  random line/head pairs equal:', n)
h = A.head(None)
print('3 raw line 16 MiB', tr(lambda: len(A.line(b'"' + b'a' * (2**24 - 3) + b'"\n', h))), '| one more', tr(lambda: A.line(b'"' + b'a' * (2**24 - 2) + b'"\n', h)))
a = (rec/'a00.o.start').read_bytes(); d = json.loads((rec/'sh15.o.start').read_bytes())
s = d['program']['definitions']['d']['sites']; s['z'] = ['let', 'z0', 'z1']; s['z0'] = ['tuple', ['za', 'zb']]; s['z1'] = ['tuple', ['zc', 'zd']]; s['zc'] = s['zd'] = ['local', 'd.z']; d['selection'] = ['d', 'z1', 1]; d['grant'] = {'W': 98, 'C': 60}
for w in (150,): 
    d['grant'] = {'W': w, 'C': 60}; b = json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode()
    p = subprocess.run([sys.argv[2], d['batch'] + '/' + d['start'], 'ordinary', 'program-stdin', str(len(b))], input=b, capture_output=True)
    L = p.stdout.splitlines(True); h = A.head(b); last = json.loads(L[-2])
    print('  16 doublings: start', len(b), 'exit', p.returncode, 'lines', len(L), 'last line', len(L[-1]), 'SR1:', tr(lambda: A.line(L[-1], h)), 'grant', d['grant'])
print('4 records no run makes, all accepted:')
f = lambda *ls: b''.join(D.decode(x, D.readhead(A.wire(h))) for x in ls)
h = A.head(b'')
print('  ', b'["r","Cg=="]\n', '->', f(b'["r","Cg=="]\n'))
h = A.head((rec/'a01.o.start').read_bytes()); other = (rec/'a00.o.rec').read_bytes().splitlines(True)
assert f(*[A.line(x, h) for x in other]) == b''.join(other); print('   head of start a01 with the lines of a00: accepted; lines reversed, doubled or last one missing:', all(f(*[A.line(x, h) for x in q]) == b''.join(q) for q in (other[::-1], other * 2, other[:-1])))
rc = json.loads((rec/'rc.json').read_text()); t = [k for k in rc if rc[k] == 2]
print('5 exit 2 without a record: SR1 is the head alone; same bytes as the run cut before its first line and for both observers:', len(t), 'streams, e.g.', t[:2])
x = [O.J(v) for v in (['c', []], ['r', ''], ['c', ['Cg==']], ['c', [['b', 0, 8]]], ['c', ['Cg==', ['b', 1, 8]]], ['c', ['', 'Cg==']])] + [b'["r", "Cg=="]\n', b'["r","Cg=="]\r\n', b'["r","Ch=="]\n', b'["r","Cg=="]', b'\xff\n', b'[' * 5000 + b'\n', b'["c",["YWFh",["b",1.0,8]]]\n']
print('6 non-canonical forms:', [tr(lambda: D.decode(q, A.head(None))) for q in x])
