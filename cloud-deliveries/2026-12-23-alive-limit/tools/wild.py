"""wild.py FIRST LAST IMAGE : programs with wrong kinds, this evaluator against the image. Ample grants, L = peak, L = peak-1, drawn grants."""
import sys, json, multiprocessing
sys.dont_write_bytecode = True
from panel import starts, image; from alive import Run, big
def part(a):
    out = []
    def go():
        for i in range(a[0], a[1]):
            for k, d in enumerate(starts(i, True)):
                r = Run(d).run(); wk = sum(e['row'] in ('add', 'sub', 'compare', 'length', 'get') and e['result'] == 'none' for e in r['events'])
                out.append({'i': i, 'k': k, 'end': r['outcome'], 'rows': {'wrong kind or outside': wk}, 'image': image(d, r, a[2])})
    big(go); return out
if __name__ == '__main__':
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    with multiprocessing.Pool(2) as p:
        for o in p.imap(part, [(a, min(a + 25, hi), sys.argv[3]) for a in range(lo, hi, 25)]):
            for x in o: print(json.dumps(x), flush=True)
