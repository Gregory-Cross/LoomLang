"""attack.py STARTS IMAGE: brackets and scales that the 0444 programs must not certify. Certified = first member of the answer is 1."""
import sys, json, random, pathlib; from math import isqrt; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import ev; from mini import Prog, swap, show, Case, NONE
SD, IM = sys.argv[1:3]; st = lambda n: json.load(open(f'{SD}/{n}.json')); D = 10**100; S = 2**448; rnd = random.Random(59)
def both(n, v, say):
    r = Prog(st(n)).run(v); c, o, e, t = ev.run(IM, swap(st(n), v)); g = ev.last(o)['projection'].get('result') if c == 0 else e
    print(f'{say}: program {n}, answer {show(r)}; evaluator {"the same" if str(show(r)) == str(g) else "DIFFERS " + str(g)}')
R = isqrt(2*S*S)
both('check_sqrt23', (0, D, 0, 1), 'scale 0, claims sqrt 2 = 0'); both('check_phi100', (0, D, 0, 1), 'scale 0, claims phi = 0')
for k in ('sqrt2', 'pi', 'log2', 'e', 'phi'): both(k + '25', (0, 10**25), 'producer with scale 0')
both('check_sqrt23', (S, 0, R, R+1), 'decimal scale 0'); both('check_sqrt23', (1, 1, 1, 2), 'scale 1, no places')
both('check_sqrt23', (4096, 1000, (5792,), 5793), 'a tuple for the lower end'); both('check_sqrt23', (4096, 1000, 5792), 'no upper end')
P = {k: Prog(st('check_' + k + '3' if k == 'sqrt2' else 'check_' + k + '25')) for k in ('sqrt2', 'phi')}; n = bad = cert = refused = 0
for s in range(1, 41):      # exhaustive: every bracket 0 <= l,h <= 4s at every scale up to 40, with 0, 1 and 2 decimal places
    for dd in (1, 10, 100):
        for k, true in (('sqrt2', isqrt(2*dd*dd)), ('phi', (dd + isqrt(5*dd*dd))//2)):
            rad = 2 if k == 'sqrt2' else 5
            for l in range(0, 4*s+1, 1 if s < 13 else 5):
                for h in range(0, 4*s+1, 1 if s < 13 else 5):
                    r = P[k].run((s, dd, l, h)); n += 1; valid = l < h and l*l <= rad*s*s < h*h; cert += r[0] == 1
                    bad += r[0] == 1 and (r[3] != true or r[4] != true) or (r[0] == 2) == valid
                    lo, hi = (l, h) if k == 'sqrt2' else ((s+l)//2, (s+h+1)//2)
                    refused += valid and r[0] == 0 and l == isqrt(rad*s*s)
print('brackets', n, 'certified', cert, 'wrong', bad, 'tightest valid brackets left undecided', refused)
pr = {k: Prog(st(k + '25')) for k in ('sqrt2', 'pi', 'log2', 'e', 'phi')}; import mpmath; mpmath.mp.dps = 60; m = dict(sqrt2=mpmath.sqrt(2), phi=(1+mpmath.sqrt(5))/2, pi=mpmath.pi, log2=mpmath.log(2), e=mpmath.e); bad = n = und = 0
for k in pr:
    for s in list(range(1, 300)) + [rnd.randrange(1, 10**rnd.randrange(3, 30)) for _ in range(300)]:
        dd = 10**rnd.randrange(0, 12); f, l, h, x, y = pr[k].run((s, dd)); n += 1; und += f == 0
        bad += not (l <= m[k]*s <= h) or f == 1 and x != int(mpmath.floor(m[k]*dd))
print('producers at scales that are no power of two:', n, 'intervals that miss or wrong digits', bad, 'undecided', und)
