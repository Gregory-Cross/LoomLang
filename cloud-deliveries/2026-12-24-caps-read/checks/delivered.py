"""The caps as they were delivered: dot/0684 (PellClosed684), dot/0687 (Tariff23), dot/0695 (Tariff25). Input: the value that run.py's adapt makes."""
from proved import b, refutation
def pell(v):
    d, x, y, mode, a0, rows = v; L = len(rows); B = max([3, b(L)]+[b(k) for k in (d, x, y, mode, a0)]+[b(k) for r in rows for k in r]); H = 2*(L+1)*(B+1)+4
    return (6+7*L)*H*H+(199+202*L)*H+172*(L+1)*b(4*H+4)+275+227*L, (19+25*L)*H+61+50*L
def squares(v):
    h, s, P, W = v; t = 2*h-1; terms = [*P, *(u for r in W for u in r[2])]; size = lambda p: sum(u[0]+u[1] for u in p); m, k = len(terms), len(W)
    V = sum(len(u[2]) for u in terms); N = max([len(u[2]) for u in terms]+[0]); I = t**N-1; E = s*I
    K = max([1, size(P)+sum((i+j)*size(p)**2 for i, j, p in W)]+[size(p)**2 for *_, p in W]+[i+j for i, j, _ in W])
    n = b(max(4, 2*h, s, I, E, m, k, N, V, K)); B = n+2*E; p = b(4*B+4); d = b(E); U = 2**d-1; S = 3*n+2*d+2*U+4*b(2*(n+U+2))
    return ((V+m)*(B*B+29*B+24*p+31)+(m+k+1)*(B*B+53*B+36*p+74+2*S)+(k+1)*(7*B*B+127*B+96*p+99)+30*B+16*p+71,
            (V+m)*(3*B+4)+(m+k+1)*(10*B+8)+(k+1)*(16*B+6)+5*B+4)
