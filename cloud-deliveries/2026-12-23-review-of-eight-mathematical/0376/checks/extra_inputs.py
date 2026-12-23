"""usage: extra_inputs.py AUTHOR native_confirm.log   Writes the inputs the author's panel should gain (in PANEL.json's form)."""
import re
from guards import *
byt = {text(v): (v, e) for v, e in BAT}; on = False; out = []
def pack(x): return x if type(x) is int else {'case': [x.c, x.t, pack(x.v)]} if type(x) is Case else [pack(y) for y in x]
more = ['(1,((0z)),0,(1,1,((1z)),(0z),()))', '(1,((0z)),2,(1z))']
for v in ((2, zm([[-1, 0], [0, 0]]), 1, (1, 0, zm([[1, 0], [0, 1]]), zv([0, 0]), zv([0, 1]))), (2, zm([[1, 1], [1, 1]]), 2, zv([-2, 1]))):
    byt[text(v)] = (v, valid(v)); more.append(text(v))        # from guards_second.py
for l in open(sys.argv[2]):
    m = re.match(r'   (\(.*\)) rules (\S+) sees', l)
    if m: out.append(m[1])
for t in out + more: v, e = byt[t]; assert unpack(pack(v)) == v; print(json.dumps({'text': t, 'expected': e, 'input': pack(v)}, ensure_ascii=False))
