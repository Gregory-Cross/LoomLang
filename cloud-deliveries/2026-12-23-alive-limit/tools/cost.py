"""cost.py BASE TRIAL time|memory|shared"""
import sys, json, os, time, statistics, resource, subprocess
sys.dont_write_bytecode = True
import e3; from hand import build, T, nest, acc
O = 'option'
def loop(k, step, a='zero'):
    """f(x)=g(x,a), g(n,a)=case n of 1(p)=>g(p,step); 0(q)=>a on a start of k nested cases"""
    p, x = nest(k); return build({'f': (['x'], ('call', 'g', 'x', '#' + a)), 'g': (['n', 'a'], acc(step))}, p, x)
def count(n, body):
    """a loop on a natural: c(n)=case compare(n,0) of 2(z)=>c(sub(n,1)); else body"""
    return build({'f': (['n'], ('an', ('compare', 'n', '#zero'), 'order', [[2, 'z', ('call', 'f', body)]], '#zero'))}, {'x': n, 'zero': 0, 'one': 1, 'e': ['tuple', []]}, 'x')
def go(exe, doc, on, lim=None):
    b = json.dumps(doc, separators=(',', ':')).encode(); env = {k: v for k, v in os.environ.items() if not k.startswith('LOOM_LIVE')}
    if on: env['LOOM_LIVE_PROFILE'] = 'live-room-trial'
    if lim is not None: env['LOOM_LIVE_LIMIT'] = str(lim)
    t = time.perf_counter(); p = subprocess.Popen([exe, 'E3/x', 'ordinary', 'program-stdin', str(len(b))], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env); p.stdin.write(b); p.stdin.close()
    _, st, ru = os.wait4(p.pid, 0); return time.perf_counter() - t, ru.ru_utime + ru.ru_stime, ru.ru_maxrss // 1024, st
if __name__ == '__main__':
    base, trial, what = sys.argv[1:4]
    if what == 'time':
        print('program                          events  most blocks alive   CPU s, median of 7: base   off    on   on/off')
        for name, d in [('count down 300, few blocks', count(300, ('sub', 'n', '#one'))), ('count down 1200, few blocks', count(1200, ('sub', 'n', '#one')))] + [('list of %d kept alive' % k, build({'f': (['x'], ('call', 'g', 'x', '#zero')), 'g': (['n', 'a'], ('an', ('compare', 'n', '#zero'), 'order', [[2, 'z', ('call', 'g', ('sub', 'n', '#one'), T('a'))]], '#zero'))}, {'x': k, 'zero': 0, 'one': 1}, 'x')) for k in (150, 300, 600)]:
            from alive import Run; import threading; r = []
            sys.setrecursionlimit(10**5); m = Run(d); m.run(); doc = e3.start(d); tt = {k: [] for k in 'bfn'}
            for _ in range(7):
                for k, exe, on in (('b', base, False), ('f', trial, False), ('n', trial, True)): tt[k].append(go(exe, doc, on)[1])
            b, f, n = (statistics.median(tt[k]) for k in 'bfn'); print('%-32s %6d %10d %36.3f %6.3f %6.3f %6.2f' % (name, len(m.ev), m.k if 'list' in name else 3, b, f, n, n / f), flush=True)
    if what == 'memory':
        print('peak of the count is constant, turns grow: resident MB of the image (switch on)')
        for k in (250, 1000, 4000, 16000):
            t = go(trial, e3.start(count(k, ('sub', 'n', '#one'))), True); print('%6d turns: %5d MB, %.2f s, exit %s' % (k, t[2], t[0], t[3]), flush=True)
        for k in (8, 14, 18, 20):    # t=[t,t] k times: 3k cells alive, 2^k leaves to print
            b = 'x'
            for i in range(k): b = ('let', 'v%d' % i, T(b, b) if i == 0 else T('v%d' % (i - 1), 'v%d' % (i - 1)), None) if False else b
            body = 'v%d' % (k - 1)
            for i in range(k - 1, -1, -1): q = 'x' if i == 0 else 'v%d' % (i - 1); body = ('let', 'v%d' % i, T(q, q), body)
            d = build({'f': (['x'], body)}, {'x': 1}, 'x'); x = e3.call(trial, e3.start(d), True); t = go(trial, e3.start(d), True)
            print('doubling %2d times: peak of the count %3d, output %9d bytes, %4d MB, end %s %s' % (k, x['peak'] or -1, len(x['raw']), t[2], x['end'], x['err'][:1]), flush=True)
    if what == 'shared':
        print('a chain of k sums add(s,s) that share their operand, W=1 so that the run ends at its second event')
        for k in (10, 16, 20, 22, 24):
            d = build({'f': (['x'], 'x')}, {'x': 1}, 'x'); d['W'] = 1; doc = e3.start(d); s = {'s0': ['local', 'f.x']}
            for i in range(1, k + 1): s['s%d' % i] = ['prim', 'add', ['s%d' % (i - 1)] * 2]
            doc['program']['definitions']['f'].update(sites=s, root='s%d' % k)
            r = [go(e, doc, on) for e, on in ((base, False), (trial, False), (trial, True))]; print('%3d: base %.2f s  off %.2f s  on %.2f s   exits %s' % (k, r[0][0], r[1][0], r[2][0], [x[3] for x in r]), flush=True)
