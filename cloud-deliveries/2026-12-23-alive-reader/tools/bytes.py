"""python3 bytes.py RSS IMAGE_NOW IMAGE_FIXED FOLDER_OF_STARTS : peak memory (KB) of both images against the cells alive."""
import json, subprocess, sys, concurrent.futures as F; sys.dont_write_bytecode = True
from pathlib import Path; from note import program, document; from count import count
def kb(img, d):
    b = json.dumps(d).encode(); p = subprocess.run([sys.argv[1], img, d['batch'] + '/' + d['start'], 'ordinary', 'program-stdin', str(len(b))], input=b, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE); assert p.returncode == 0; return int(p.stderr.decode().split('\n')[-2])
jobs = []; G = {'W': 10**9, 'C': 10**9, 'L': 10**9}
for f in sorted(Path(sys.argv[4]).rglob('*input-1.start.json')):
    d = json.loads(f.read_text()); d['grant'] = G; d['context']['descriptors']['profile'] = 'a4-live'; jobs.append((f.name[:24], d))
deep = "main(x) = f(x)\nf(n) = case cmp(n,0) of order {1(e) -> 0} else 1 + f(n-1)"
lst = "main(x) = go(x, 0)\ngo(n,l) = case cmp(n,0) of order {1(e) -> l} else go(n-1, <n,l>)"
for n in (10, 100, 300, 600): jobs.append(('waiting %d deep' % n, document(program(deep), n, G, 'a4-live')))
for n in (10, 300, 1000, 3000): jobs.append(('list of %d pairs' % n, document(program(lst), n, G, 'a4-live')))
def job(j): m = count(j[1]); return '%-24s events %6d  alive %6d  now %6d KB  fixed %6d KB' % (j[0], m.events, m.largest, kb(sys.argv[2], j[1]), kb(sys.argv[3], j[1]))
with F.ThreadPoolExecutor(4) as e:
    for r in e.map(job, jobs): print(r, flush=True)
