"""python3 leak.py RSS PROFILE IMAGE... : a loop with a constant amount alive; peak memory of the image, record thrown away."""
import json, subprocess, sys, concurrent.futures as F; sys.dont_write_bytecode = True
from note import program, document; from attack_programs import LOOPS
def run(a):
    img, name, n = a; g = {'W': 10**9, 'C': 10**9, **({'L': 10**9} if sys.argv[2] == 'a4-live' else {})}; b = json.dumps(document(program(LOOPS[name]), n, g, sys.argv[2])).encode()
    p = subprocess.run([sys.argv[1], img, 'r/s', 'ordinary', 'program-stdin', str(len(b))], input=b, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE); return '%-10s %-22s %6d turns %7s KB' % (img.split('/')[-2], name, n, p.stderr.decode().split('\n')[-2])
with F.ThreadPoolExecutor(4) as e:
    for r in e.map(run, [(i, k, n) for i in sys.argv[3:] for k in LOOPS for n in (10, 5000, 10000, 20000)]): print(r, flush=True)
