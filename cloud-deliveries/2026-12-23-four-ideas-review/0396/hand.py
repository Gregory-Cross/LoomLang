"""Hand formulas, no evaluator. Written before model.py or the reference evaluator was run on these programs.
Sources: the study's own listings of sum and fib; tariff E3-b. get(s, lit i) = 1 + 1 + (2 + bits i)."""
def b(n): return max(1, n.bit_length())
def add(x, y): A, B = b(x), b(y); return A+B+3*(max(A,B)+1)+4*b(2*(A+B+2)), b(x+y)
def sub(x, y): A, B = b(x), b(y); return 2*A+B+2*(max(A,B)+1)+4*b(2*(A+B+2)), b(max(0,x-y))
def cmp(x, y): A, B = b(x), b(y); return A+B+4+4*b(2*(A+B+2))+(2*A if A==B else 0), 2
G = lambda i: 4 + b(i)
def total(parts, plain, events): return plain + sum(w for w,_ in parts), sum(c for _,c in parts), events
def sum_(n, mode):
    P = [(b(n)+4, 3)]                                    # seed tuple(n,0)
    plain = 1+2+1+3+5-1; ev = 1+2+1+1+3+2                # entry, seed reads, bound, drive(seed,bound), get(result,1)
    r, a = n, 0
    for _ in range(n):
        P += [sub(r,1), add(a,r)]; a += r; r -= 1; P += [(b(r)+b(a)+3, 3)]
        plain += 2 + G(0) + 1 + G(1) + G(0); ev += 2+3+1+1+3+3+1+1
    return ends(P, plain, ev, n, mode)
def fib(n, mode):
    P = [(b(n)+2+4, 4)]                                  # seed tuple(n,0,1)
    plain = 1+3+1+3; ev = 1+3+1+1+3
    r, x, y = n, 0, 1
    for _ in range(n):
        P += [sub(r,1), add(x,y)]; r -= 1; x, y = y, x+y; P += [(b(r)+b(x)+b(y)+4, 4)]
        plain += 2 + G(0) + 1 + G(2) + G(1) + G(2); ev += 2+3+1+1+3+3+3+1+1
    P += [(b(x)+b(y)+3, 3)]; plain += G(1) + G(2); ev += 7  # tuple(get(result,1), get(result,2))
    return ends(P, plain, ev, n, mode)
def ends(P, plain, ev, n, mode):
    if mode == 'count':
        P += [(1+b(i), b(i)) for i in range(n)]; return total(P, plain+2, ev+2+n)
    for r in range(n+1): P += [cmp(r, 0)]                # n true tests and one false
    plain += (n+1)*(2+G(0)+1); ev += (n+1)*(2+3+1+1)
    if mode == 'self': return total(P, plain+2*n+1, ev+2*n+1)     # per turn: read limit, call; at the end: read s
    if mode == 'while': return total(P, plain+n+1, ev+n+1)        # seed read once, one turn event per turn
if __name__ == '__main__':
    for f, n in ((sum_, 4), (fib, 5)):
        for m in ('self', 'count', 'while'): print(f.__name__.strip('_'), n, m, *f(n, m))
