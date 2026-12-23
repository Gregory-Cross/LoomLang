"""Raise every whole number of a record by one, one at a time: is the false copy refused, or drawn, and does the picture change?
usage: one_number.py REC_DIR DRAW.PY..."""
import collections, copy, json, runpy, sys
from pathlib import Path
for name in sys.argv[2:]:
    m = runpy.run_path(name); c = collections.Counter()
    for b in ('C-cut-construction.ordinary', 'J-case-analysis.linked-exact', 'H-unmatched.ordinary'):
        raw = Path(sys.argv[1], b + '.jsonl').read_bytes(); rs = [json.loads(l) for l in raw.splitlines()]
        pic = lambda r: m['draw'](*m['parse'](r, 'E3'), 'hybrid', 'external-unverified')
        base, paths = pic(raw), []
        def walk(x, p):
            if isinstance(x, (dict, list)):
                for k, v in (x.items() if isinstance(x, dict) else enumerate(x)):
                    if k != 'start_context': walk(v, p + (k,))
            elif type(x) is int: paths.append(p)
        walk(rs, ())
        for p in paths:
            q = copy.deepcopy(rs); o = q
            for k in p[:-1]: o = o[k]
            o[p[-1]] += 1
            try: s = pic(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in q).encode())
            except Exception: c['refused'] += 1; continue
            c['drawn, same picture' if s == base else 'DRAWN, false picture'] += 1
            if s != base: c['    ' + '.'.join(str(k) for k in p[1:] if type(k) is not int)] += 1
    print(Path(name).name, dict(c))
