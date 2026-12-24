"""The four inputs of the two chosen programs, built from names, and the walk over more and more input lines.
usage: inputs.py EVALUATOR [LINES ...]"""
import json, sys, time
import drawn, loom
land = 'Belgium France Germany Luxembourg Netherlands Switzerland Austria Italy Spain Portugal'.split()
borders = '''Belgium-France Belgium-Germany Belgium-Luxembourg Belgium-Netherlands France-Germany France-Luxembourg Germany-Luxembourg
Germany-Netherlands France-Switzerland Germany-Switzerland France-Italy Switzerland-Italy Germany-Austria Switzerland-Austria Austria-Italy
France-Spain Spain-Portugal'''.split()
state = 'Nevada California Oregon Idaho Utah Arizona'.split()
lines = '''Nevada-California Nevada-Oregon Nevada-Idaho Nevada-Utah Nevada-Arizona California-Oregon Oregon-Idaho Idaho-Utah Utah-Arizona
Arizona-California'''.split()
def rows(names, pairs):
    r = [0] * len(names)
    for p in pairs: a, b = (names.index(x) for x in p.split('-')); r[a] |= 1 << b; r[b] |= 1 << a
    return r
AND, OR, XOR, NOT = range(4)
def carry(forget=False):   # lines 0-2: the digits of a, 3-5: of b, the lowest first
    school = [[AND, 0, 3], [AND, 1, 4], [XOR, 1, 4], [AND, 8, 6], [OR, 7, 9], [AND, 2, 5], [XOR, 2, 5], [AND, 12, 10], [OR, 11, 13]]
    # lines 6-8: a place makes a carry; 9, 10: the places 1 and 2 pass one on; then all three ways to the last carry side by side
    fast = [[AND, 0, 3], [AND, 1, 4], [AND, 2, 5], [OR, 1, 4], [OR, 2, 5], [AND, 10, 7], [AND, 10, 9], [AND, 12, 6], [OR, 8, 11], [OR, 14, 13]]
    if forget: fast[7] = [AND, 10, 6]
    return [6, school, fast]
INPUTS = {'21-colours': [[10, 4, rows(land, borders), [0, 1, 2, 3, 1, 0, 1, 2, 0, 1], [0, 1, 2, 3]],
                         [6, 4, rows(state, lines), [3, 0, 1, 0, 1, 2], [0, 1, 2, 3]]],
          '22-circuits': [carry(), carry(True)]}
def all_and(n): return [n, [[AND, 0, 1]] + [[AND, n + i, i + 2] for i in range(n - 2)], [[XOR, 0, 0]]]
if __name__ == '__main__':
    a, b = (json.loads(next((drawn.HERE / 'programs').glob(w + '-*.json')).read_text()) for w in 'ab')
    for t, k, judge in ((a, '21-colours', drawn.judge_a), (b, '22-circuits', drawn.judge_b)):
        for x in INPUTS[k]: r = loom.run(sys.argv[1], loom.start(t, x)); print(k, json.dumps(x), r, judge(x, r[0]))
    n = INPUTS['21-colours'][1]; print('Nevada needs', drawn.least_colours(6, [[n[2][i] >> j & 1 for j in range(6)] for i in range(6)]), 'colours')
    for m in map(int, sys.argv[2:]):
        s = time.time(); r = loom.run(sys.argv[1], loom.start(b, all_and(m)), 1000); print(m, 'input lines:', r, round(time.time() - s, 1), 's', flush=True)
