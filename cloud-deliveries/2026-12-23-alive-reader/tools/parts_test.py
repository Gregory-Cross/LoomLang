"""python3 parts_test.py IMAGE FIRST COUNT : lists of drawn runs pass the check; the same run under a3b-pair prints a text whose list is the same; damaged lists are refused."""
import sys, random, json, collections; sys.dont_write_bytecode = True
from draw import draw; from note import document; from image import run; from parts import *
CH = {'option': 2, 'order': 3, 'truth': 2}; t = collections.Counter(); r = random.Random(5)
for seed in range(int(sys.argv[2]), int(sys.argv[2]) + int(sys.argv[3])):
    defs, x = draw(seed, False); g = {'W': 450, 'C': 10**5}
    new = run(sys.argv[1], document(defs, x, {**g, 'L': 10**5}, 'a4-live')); old = run(sys.argv[1], document(defs, x, g, 'a3b-pair')); p = old['rows'][-1]['projection']
    if new['end'] not in ('result', 'failure'): t['no list'] += 1; assert new['blocks'] is None; continue
    b, roots = new['blocks'], new['roots']; bad = check(b, roots, CH); assert bad is None, (seed, bad, b); t['lists'] += 1; t['long ones'] += len(b) > 4
    texts = [p['result']] if 'result' in p else p['failure']['payload']['arguments']
    for root, s in zip(roots, texts): assert text(b, root) == str(s) and size(b, root) == len(str(s))
    if new['end'] == 'result': assert from_text(texts[0], CH) == (b, roots[0]); t['old text gives the same list'] += 1
    for kind in ('swap', 'double', 'extra', 'root', 'digit'):                         # planted damage
        c = json.loads(json.dumps(b)); q = list(roots); i = r.randrange(len(c))
        if kind == 'swap' and len(c) > 1: j = r.randrange(len(c) - 1); c[j], c[j + 1] = c[j + 1], c[j]
        elif kind == 'double': c.append(c[i])
        elif kind == 'extra': c.append(['natural', 987654321])
        elif kind == 'root' and len(c) > 1: q[0] = (q[0] + 1) % len(c)
        elif kind == 'digit' and c[i][0] == 'case': c[i][3] = 7
        else: continue
        t[kind + (' refused' if check(c, q, CH) else ' ACCEPTED')] += 1
print(dict(t))
