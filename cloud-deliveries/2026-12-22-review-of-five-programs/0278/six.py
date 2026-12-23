"""n=6 (and 7 where it fits): document size, own meter, the author's envelope bounds one by one. usage: six.py"""
import sys, time; sys.path[:0] = ['.', '../shared']; from common import *
def env(n, q):
    m = n*(n-1)//2; p = math.factorial(n); L = 1 << m
    V = 20+(n+2)**2+5*(m+2)+p*(20+4*(n+2)**2+4*(m+n+2)*(n+2)); G = lambda k: 2+k*(2*m+10); Z = lambda k: 2+k*((p+1)*(m+3)+5)
    T = {'canonical': V+G(L)+Z(L), 'burnside': V+p*(m*(m+1)+3*m+8)+q+11, 'certify': V+G(q)+Z(q)+q*(p+2)+10}
    M = p*L; b = M.bit_length(); w = 5*b+4+4*(4*b+4).bit_length(); return dict(V=V, G=G, S=Z, T=T, M=M, w=w, c=max(b, 2))
CAT = 'mul fact distinctBefore permValues permOK prefix index routeWalk routeOK catRows catOK tri powtwo'.split()
for n in range(8):
    for arm in ARMS:
        if n == 7 and arm != 'burnside': continue
        d0 = doc(arm); defs = d0['program']['definitions']; names = list(defs); t = time.time(); x = valid(arm, n) ; e = env(n, cq := {0:1,1:1,2:2,3:4,4:11,5:34,6:156,7:1044}[n])
        size = len(json.dumps(with_input(arm, x), separators=(',', ':'))) if n < 7 else 0
        r = next(meter(build(arm), [x], names)); B = r['bodies']; tot = sum(B.values()); lab = len(x[3]) if arm != 'burnside' else 0
        walk = 1 + 4 + (len(x[1])*(n+1)+len(x[2])*(n*(n-1)//2+1)) + lab*(n*(n-1)//2+1)
        maxs = max(len(f['sites']) for f in defs.values())
        ok = tot <= e['T'][arm] and r['maxnat'] <= max(e['M'], 1) and r['paid'] <= 1+543*e['T'][arm] and r['W'] <= r['paid']*e['w'] and r['C'] <= r['paid']*e['c'] and maxs <= 543
        print(f"n={n} {arm}: result {r['result']} W={r['W']} C={r['C']} paid={r['paid']} | bodies {tot} <= {e['T'][arm]} | max natural made {r['maxnat']} <= pL={e['M']} | most sites in one definition {maxs} | paid envelope {1+543*e['T'][arm]} (x{(1+543*e['T'][arm])/r['paid']:.0f}) W envelope {(1+543*e['T'][arm])*e['w']} (x{(1+543*e['T'][arm])*e['w']/r['W']:.0f}) | bounds hold: {ok} | document {size} bytes, input walk {walk} | {time.time()-t:.1f}s", flush=True)
        if n > 1:
            fixed = sum(B.get(k, 0) for k in ('tri', 'mul', 'fact', 'catOK')) + 1 + (B['powtwo'] if arm != 'burnside' else 0); f0 = 20+(n+2)**2+5*(m0 := n*(n-1)//2+2)
            row = sum(B.get(k, 0) for k in ('distinctBefore', 'permValues', 'permOK', 'prefix', 'index', 'routeWalk', 'routeOK', 'catRows')) + math.factorial(n)*(n+1); rowb = math.factorial(n)*(20+4*(n+2)**2+4*(m0+n)*(n+2))
            print(f"    V taken apart: start-up helpers {fixed} against 20+(n+2)^2+5(m+2)={f0}: {'holds' if fixed <= f0 else 'DOES NOT HOLD'}; table rows <= {row} against {rowb}; together {'hold' if fixed+row <= f0+rowb else 'FAIL'}")
        if n >= 4: print('    bodies:', {k: v for k, v in B.items() if v})
