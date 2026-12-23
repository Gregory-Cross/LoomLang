"""Wrong inputs on the reference evaluator itself, mostly n=2,3; result and price also against the own meter where it can hold the numbers. usage: evalattack.py"""
import sys; sys.path[:0] = ['.', '../shared']; from common import *; import refrun
big = 1 << 200
def show(arm, name, x, grant=10**6, literal=None):
    d = with_input(arm, x if literal is None else valid(arm, 3), grant)
    if literal: literal(d)
    r = refrun.run(REF, d); m = ''
    if literal is None and r.get('ending') == 'return' and str(big) not in text(x):
        q = next(meter(W + '/' + arm, [x], list(d['program']['definitions']))); m = 'meter equal: %s' % ((q['W'], q['C'], q['paid']) == (r['W'], r['C'], r['paid']) and (q['result'] == r['result'] or type(q['result']) == str and type(r['result']) == str))
    print(arm, '|', name, '->', r.get('ending'), 'result', r.get('result'), 'W', r['W'], 'C', r['C'], 'paid', r['paid'], m, r.get('error', '')[:200], flush=True)
for arm in ARMS:
    v = valid(arm, 3); n, P, R = v[:3]; A = v[3:]; inv = lambda r: tuple(r.index(k) for k in range(len(r)))
    sw = lambda T, i, j: tuple(T[j] if k == i else T[i] if k == j else t for k, t in enumerate(T))
    show(arm, 'right', v); show(arm, 'rows 1,2 swapped in P and R', (n, sw(P, 1, 2), sw(R, 1, 2)) + A); show(arm, 'rows 3,4 swapped in R alone', (n, P, sw(R, 3, 4)) + A)
    show(arm, 'R of the inverse permutations', (n, P, tuple(map(inv, R))) + A); show(arm, 'row 2 doubled over row 3', (n, P[:3] + (P[2],) + P[4:], R[:3] + (R[2],) + R[4:]) + A)
    show(arm, 'last row missing', (n, P[:-1], R[:-1]) + A); show(arm, 'five fields', v + (0, 0)[:5 - len(v)]); show(arm, 'n=2 with tables of 3', (2, P, R) + A)
    show(arm, 'n=4 with tables of 3', (4, P, R) + A); show(arm, 'n too large (2^200)', (big, P, R) + A, 20000); show(arm, 'a point 2^200', (n, ((0, 1, big),) + P[1:], R) + A)
    show(arm, 'an edge number 2^200', (n, P, ((0, 1, big),) + R[1:]) + A); show(arm, 'n is a tuple', ((3,), P, R) + A); show(arm, 'n is none', (NONE, P, R) + A)
    show(arm, 'P is a natural', (n, 6, R) + A); show(arm, 'a point is a tuple', (n, ((0, 1, (2,)),) + P[1:], R) + A); show(arm, 'an edge number is none', (n, P, ((0, 1, NONE),) + R[1:]) + A)
    show(arm, 'the whole input is a natural', 3); show(arm, 'the whole input is none', NONE)
    def order_n(d):                       # the case value order.1 in the place of n
        empty = d['builtin_pool'][0]; d['pool']['ord'] = ['case', 'order', 3, 1, empty]; o = d['pool'][d['admissions']['offer']]; o[1][0] = 'ord'
    show(arm, 'n is the case value order.1', None, literal=order_n)
    if A:
        B = A[0]; show(arm, 'A: one graph left out', (n, P, R, B[:1] + B[2:])); show(arm, 'A: a graph with entry 2', (n, P, R, B[:-1] + ((1, 1, 2),))); show(arm, 'A: a graph entry is none', (n, P, R, ((0, 0, NONE),) + B[1:]))
        show(arm, 'A: a graph is a natural', (n, P, R, B[:-1] + (7,))); show(arm, 'A: a graph with four entries', (n, P, R, B[:-1] + ((1, 1, 1, 0),)))
    if arm == 'certify':
        show(arm, 'A: 001 replaced by 010 (not least)', (n, P, R, ((0, 0, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)))); show(arm, 'A: 001 and 010 both', (n, P, R, ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (1, 1, 1)))); show(arm, 'A empty', (n, P, R, ()))
