"""python3 attack.py IMAGE RSS : programs made to break the rules of A-c, the proof of BOUND.md, and the list of A-e.5."""
import json, subprocess, sys, time, concurrent.futures as F; sys.dont_write_bytecode = True
from note import program, document; from count import count
img, rss = sys.argv[1:3]; big = 10**9
def run(a):
    name, text, x, L = a; d = document(program(text), x, {'W': big, 'C': big, 'L': L}, 'a4-live'); b = json.dumps(d).encode(); t = time.time()
    p = subprocess.Popen([rss, img, 'r/s', 'ordinary', 'program-stdin', str(len(b))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE); p.stdin.write(b); p.stdin.close(); n = m = 0; last = b''; g = [0]
    for last in p.stdout: n += len(last); m = max(m, len(last))
    e = p.stderr.read().decode().split('\n'); q = json.loads(last) if last else {}
    return '%-34s L=%-10s exit %s peak %-6s record %10d longest %8d last %8d memory %6s KB %5.1f s %s' % (name, L if L < big else '-', p.wait(), q.get('largest_alive'), n, m, len(last), e[-2], time.time() - t, json.dumps(q.get('projection', {}).get('stop', '')))
loop = "main(x) = go(x, <x,x>)\ngo(n,t) = case cmp(n,0) of order {1(e) -> t} else go(n-1, <n,t[0]>)"
deep = "main(x) = f(x)\nf(n) = case cmp(n,0) of order {1(e) -> 0} else 1 + f(n-1)"
mutual = "main(x) = a(x)\na(n) = case cmp(n,0) of order {1(e) -> 0} else b(n-1)\nb(n) = case cmp(n,0) of order {1(e) -> 1} else a(n-1)"
def lets(k, end): return "main(x) = " + ''.join('let v%d = x in ' % i for i in range(k)) + end + "\nid(y) = y"
def doubling(k): return "main(x) = " + ''.join('let v%d = <%s,%s> in ' % (i, *(['v%d' % (i - 1) if i else 'x'] * 2)) for i in range(k)) + 'v%d' % (k - 1)
same10 = "main(x) = go(x, 0)\ngo(n,l) = case cmp(n,0) of order {1(e) -> l} else go(n-1, <0,0,0,0,0,0,0,0,0,0,0,0,l>)"
num = "main(x) = go(x, 0)\ngo(n,l) = case cmp(n,0) of order {1(e) -> l} else go(n-1, <n,l>)"
J = [('loop, constant, 100 turns', loop, 100, big), ('loop, constant, 1000 turns', loop, 1000, big), ('loop, constant, 10000 turns', loop, 10000, big),
     ('waiting, 100 deep', deep, 100, big), ('waiting, 1000 deep', deep, 1000, big), ('a and b in last place, 100', mutual, 100, big), ('a and b in last place, 1000', mutual, 1000, big),
     ('200 names, then x', lets(200, 'x'), 1, big), ('200 names, then id(x)', lets(200, 'id(x)'), 1, big), ('200 names, then x, L = 1', lets(200, 'x'), 1, 1),
     ('x*x, 3000 digits, refused by L', "main(x) = mul(x,x)", 2**3000 - 1, 5), ('x*x, 3000 digits', "main(x) = mul(x,x)", 2**3000 - 1, big), ('x, 3000 digits', "main(x) = x", 2**3000 - 1, big),
     ('doubling 200', doubling(200), 7, big), ('list, 12 equal fields, 500', same10, 500, big), ('list, 12 equal fields, 1000', same10, 1000, big), ('list, first field differs, 1000', num, 1000, big)]
with F.ThreadPoolExecutor(3) as e:
    for r in e.map(run, J): print(r, flush=True)
