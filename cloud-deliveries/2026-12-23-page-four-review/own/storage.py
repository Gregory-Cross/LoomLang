"""storage.py EVALUATOR EXAMPLE.json : runs that get too little memory from outside; exit and what stands on the channels"""
import sys, json, subprocess, copy, collections, concurrent.futures as F
EV = sys.argv[1]; base = json.load(open(sys.argv[2])); jobs = []
def doc(op, x, y, W=10**9, C=10**9):
    D = copy.deepcopy(base); D['pool'] = {'x': x, 'y': y}; D['grant'] = {'W': W, 'C': C}; D['program']['definitions']['d']['sites']['n'][1] = op; return json.dumps(D).encode()
docs = {'13 divmod 3': doc('divmod', 13, 3), '1 shl 2000000': doc('shl', 1, 2000000), 'funded division, 60000 digits by 30000': doc('divmod', ['natural', 60000, '1' * 60000], ['natural', 30000, '1' * 30000], 10**15)}
for n, b in docs.items():
    for m in (3000, 4000, 5000, 6000, 8000, 10000, 12000, 16000, 24000, 32000, 48000, 64000): jobs.append((n, b, m))
def go(j):
    n, b, m = j
    try: p = subprocess.run(['bash', '-c', f'ulimit -v {m}; ulimit -c 0; exec "$0" B/s ordinary program-stdin {len(b)}', EV], input=b, capture_output=True, timeout=12)
    except subprocess.TimeoutExpired: return n, m, 'over 12 s', 0, ''
    return n, m, p.returncode, p.stdout.count(b'\n'), p.stderr.decode(errors='replace').strip()[:90]
for r in F.ThreadPoolExecutor(4).map(go, jobs): print(*r, sep=' | ')
