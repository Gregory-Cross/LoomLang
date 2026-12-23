"""n=7: the certificate checker on the own meter (no evaluator: its walk limit refuses the tables), and the envelope table of REPORT section 4 again."""
import sys, time; sys.path[:0] = ['.']; from common import *
rep = {(6,'canonical'):(232114297012,36441944630884,5802857425300),(6,'burnside'):(510385249,80130484093,12759631225),(6,'certify'):(1560062350,244929788950,39001558750),
 (7,'canonical'):(137839763959717,28394991375701702,4686551974630378),(7,'burnside'):(5356451194,1103428945964,182119340596),(7,'certify'):(75372658207,15526767590642,2562670379038)}
for (n, arm), want in rep.items():
    m = n*(n-1)//2; p = math.factorial(n); L = 2**m; q = {6:156, 7:1044}[n]; k = {'canonical': L, 'certify': q}.get(arm)
    T = 20+(n+2)**2+5*(m+2)+p*(20+4*(n+2)**2+4*(m+n+2)*(n+2)) + (p*(m*(m+1)+3*m+8)+q+11 if k is None else 4+k*(2*m+10)+k*((p+1)*(m+3)+5)) + (q*(p+2)+10 if arm == 'certify' else 0)
    b = (p*L).bit_length(); e = 1+543*T; w = max(5*b+4+4*(4*b+4).bit_length(), 5*b+3+4*(4*b+4).bit_length(), 4*b+4+4*(4*b+4).bit_length()); print(n, arm, (e, e*w, e*b), 'equals report:', (e, e*w, e*b) == want, flush=True)
t = time.time(); x = valid('certify', 7); print('representatives', len(x[3]), '%.0fs' % (time.time()-t), flush=True)
r = next(meter(W + '/certify', [x], list(doc('certify')['program']['definitions']))); print('certify n=7 own meter', r)
