"""The result as a tree and as a list of blocks: printing.py TREE_IMAGE LIST_IMAGE
Doubling: k lets, each a pair of the last one. Nested: a list of n pairs built by a loop. Prints peak, bytes of the last line, memory (MB)."""
import sys, json, subprocess, resource, lang, os, concurrent.futures as F
X, L = lang.X, lang.L
def doubling(k):
    e = X('v%d' % k)
    for i in range(k, 0, -1): p = X('v%d' % (i - 1)) if i > 1 else X('x'); e = ('let', 'v%d' % i, ('tuple', p, p), e)
    return {'main': (['x'], e)}, 7
def nested(n): return {'main': (['x'], ('call', 'go', X('x'), L(()))), 'go': (['n', 'l'], ('of', ('compare', X('n'), L(0)), 'order', [(1, 'b', X('l'))],
    ('call', 'go', ('sub', X('n'), L(1)), ('tuple', X('n'), X('l')))))}, n
def tree(blocks, root):
    out = []
    for b in blocks: out.append(str(b[1]) if b[0] == 'natural' else '⟨' + ','.join(out[i] for i in b[1]) + '⟩' if b[0] == 'tuple' else '%s.%d(%s)' % (b[1], b[3], out[b[4]]))
    return out[root]
def job(a):
    name, img, prog, n = a; d = json.dumps(lang.doc(*prog(n), {'W': 10**9, 'C': 10**9, 'L': 10**9})).encode()
    p = subprocess.Popen(['/usr/bin/env', 'python3', '-c', "import sys,resource,subprocess as s\n"
      "resource.setrlimit(resource.RLIMIT_AS,(7<<30,7<<30))\np=s.Popen([sys.argv[1],'b/p','ordinary','program-stdin',sys.argv[2]],stdout=s.PIPE,stderr=s.DEVNULL)\nl=b''\nt=0\n"
      "for l in p.stdout: t+=len(l)\np.wait()\nm=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss//1024\nsys.stdout.buffer.write(b'%d %d %d %d\\n'%(p.returncode,t,len(l),m)+(l if len(l)<3000000 else b''))", img, str(len(d))], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    out, _ = p.communicate(d); head, _, last = out.partition(b'\n'); return a, head.decode().split(), last
def main():
    t, l = sys.argv[1:3]; jobs = [(w, i, doubling, k) for k in (6, 14, 18) for w, i in (('tree', t), ('list', l))] + [('list', l, doubling, 200)] + [(w, i, nested, n) for n in (100, 400) for w, i in (('tree', t), ('list', l))]
    seen = {}
    with F.ThreadPoolExecutor(3) as e:
        for (w, i, p, n), (code, tot, last, mb), line in e.map(job, jobs):
            j = json.loads(line) if line else None
            print('%-8s %4d %s exit %s largest_alive %s last line %s bytes, whole record %s bytes, memory %s MB' % (p.__name__, n, w, code, j and j['largest_alive'], last, tot, mb), flush=True)
            if j: q = j['projection']; seen[p, n, w] = q['result'] if w == 'tree' else tree(q['blocks'], q['result']) if n < 100 or p is nested else None
    for (p, n, w), v in seen.items():
        if w == 'tree': print(p.__name__, n, 'the list unfolds to the printed tree:', v == seen.get((p, n, 'list')))
if __name__ == "__main__": main()
