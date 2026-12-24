"""B's allowance against runs: the hand formula of 0596, a tighter one, and the paid price on chosen and on all small inputs.
    python3 allowance.py EVALUATOR_MEASURE PROGRAM wide|small     (wide: widest inputs that pass; small: every passing input, n, m <= 3)"""
import itertools, json, math, subprocess, sys, tempfile

MEASURE, PROGRAM, MODE = sys.argv[1:4]

def L(n): return max(0, math.ceil(math.log2(max(1, n))))
def hand(n, m):                                   # 0596 ALLOWANCE.md: W = C = 128 D A
    D = n + m + 10
    A = 1 + 1000 * (1 + 2 * (m + 1) + m * (L(n) + 1))
    return 128 * D * A, 128 * D * A
def tight(n, m):                                  # PROPOSED here
    k = (m + 1) * (L(n) + 2) * (n + 40)
    return 10 * k, 4 * k

def run(inp):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        json.dump(inp, f)
    out = subprocess.run([sys.executable, MEASURE, PROGRAM, f.name, '--W', str(10**13), '--C', str(10**13),
                          '--kind', 'value', '--profile', 'a4-pair'], capture_output=True, text=True).stdout
    d = json.loads(out)
    return d['ending_line'], d['paid_work'], d['paid_construction']

def wide(n, m, kind):                             # every row the widest that passes; all unknowns 1, all rows chosen
    if kind == 0:
        r = (2**n - 1) | ((n % 2) << n)
        return [n, [r] * m, 0, 2**n - 1]
    rows = [2**n - 1 | 1 << n] * (m - 1)          # an odd count of rows 1..1|1 and one fix-up row give 0 = 1
    acc = 0
    for r in rows: acc ^= r
    rows.append(acc ^ (1 << n))
    return [n, rows, 1, 2**m - 1]

worst = 0
def show(n, m, inp):
    global worst
    end, w, c = run(inp)
    hw, hc = hand(n, m); tw, tc = tight(n, m)
    ok = w <= tw and c <= tc
    worst = max(worst, w / tw, c / tc)
    return end, w, c, ok

if MODE == 'wide':
    for n, m in [(0, 1), (1, 1), (1, 4), (2, 2), (4, 1), (4, 4), (8, 8), (16, 16), (32, 32), (64, 64), (128, 128), (32, 128), (128, 8), (256, 256), (512, 512)]:
        for kind in (0, 1):
            if kind == 1 and m == 0: continue
            end, w, c, ok = show(n, m, wide(n, m, kind))
            print(json.dumps({'n': n, 'm': m, 'kind': kind, 'ending': end, 'W': w, 'C': c, 'tight': tight(n, m),
                              'hand': hand(n, m)[0], 'within': ok}), flush=True)
else:
    count = bad = 0
    for n in range(0, 4):
        for m in range(0, 4):
            for rows in itertools.product(range(2 ** (n + 1)), repeat=m):
                for kind, lim in ((0, 2 ** n), (1, 2 ** m)):
                    for w in range(lim):
                        if kind == 0 and not all(bin(r & w & (2**n - 1)).count('1') % 2 == r >> n & 1 for r in rows): continue
                        if kind == 1:
                            acc = 0
                            for i, r in enumerate(rows):
                                if w >> i & 1: acc ^= r
                            if acc != 1 << n: continue
                        end, W, C, ok = show(n, m, [n, list(rows), kind, w])
                        count += 1; bad += not ok or 'linear' not in end
    print(json.dumps({'passing inputs run': count, 'over the tight formula or not a yes': bad}))
print('largest share of the tight formula used:', round(worst, 3))
