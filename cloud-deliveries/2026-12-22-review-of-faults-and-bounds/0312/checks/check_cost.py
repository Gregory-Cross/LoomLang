"""check_cost.py DELIVERY LETS: time of the delivered check() alone, on a right certificate written by hand for lets that pair a value with itself."""
import sys, time, resource, random, gen, author
resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30)); B, C, K = author.load(sys.argv[1]); n = int(sys.argv[2])
s = gen.Doc(random.Random(0)); S = {'z': ['literal', s.label(0)]}
for i in range(n): b = ['local', 'd.p' if i == 0 else 'd.l%d' % (i-1)]; S.update({'a%d' % i: b, 'b%d' % i: b, 't%d' % i: ['tuple', ['a%d' % i, 'b%d' % i]], 'l%d' % i: ['let', 't%d' % i, 'l%d' % (i+1) if i+1 < n else 'z']})
s.defs = {'d': {'parameters': ['p'], 'root': 'l0', 'sites': S}}; doc, _ = gen.wrap(s, 3, 'X')
A = [['n', 2, 3]]
def body(e): w = 1+(2+4+3)+(n-1)*(2+2+3); return [[w+e, 3*n, 3*n+1+e]]*2
c = {'definition': 'd', 'args': [A], 'table': [{'definition': 'd', 'args': [A], 'rank': 0, 'summary': [[['n', 0, 0]], body(0), None]}],
     'bounds': {'return': body(1), 'failure': None, 'ideal': body(1), 'prefix': body(1), 'result_width': [1, 1], 'funded': True, 'preentry': False}}
t = time.time()
try: r = K.check(doc, c)
except MemoryError: r = 'raises MemoryError'
print(n, 'lets: check()', r, round(time.time()-t, 1), 's')
