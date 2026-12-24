"""Build; for each 'This simp argument is unused' warning remove that argument at its position. Repeat until none."""
import re, subprocess, sys, os
from collections import defaultdict
for rnd in range(6):
    out = subprocess.run(['lake', 'build', 'Shelf4'], capture_output=True, text=True).stdout
    ws = re.findall(r'warning: (Shelf4/\S+?\.lean):(\d+):(\d+): This simp argument is unused', out)
    others = [l for l in out.splitlines() if ('warning:' in l or 'error' in l) and 'simp argument' not in l]
    print('round', rnd, 'unused simp args', len(ws), 'other', len(others)); [print('  ', o[:200]) for o in others[:30]]
    if not ws: break
    by = defaultdict(list)
    for f, l, c in ws: by[f].append((int(l), int(c)))
    for f, pos in by.items():
        lines = open(f).read().split('\n')
        for l, c in sorted(pos, reverse=True):
            t = lines[l - 1]
            # the argument runs to the next , or ] at depth 0
            d, j = 0, c
            while j < len(t):
                ch = t[j]
                if ch in '([{⟨': d += 1
                elif ch in ')]}⟩':
                    if d == 0: break
                    d -= 1
                elif ch == ',' and d == 0: break
                j += 1
            if j < len(t) and t[j] == ',':
                t = t[:c] + t[j + 1:]
            else:  # last argument: remove the comma before it
                k = c - 1
                while t[k] == ' ': k -= 1
                t = t[:k] + t[j:] if t[k] == ',' else t[:c] + t[j:]
            lines[l - 1] = t
        open(f, 'w').write('\n'.join(lines))
