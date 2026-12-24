"""Plants one fault at a time into a copy of the tool; every one has to be noticed by a check. Usage: faults.py SHELF"""
import pathlib, subprocess, sys, tempfile, concurrent.futures as cf
here = pathlib.Path(__file__).resolve().parent; good = (here.parent / 'tool/loomtext.py').read_text()
FAULTS = [  # what, old text, new text
 ('- with its operands swapped, in reader and writer alike', [("Node('prim', t.line, [n, self.product()], name=SIGNS[t.text])", "Node('prim', t.line, [self.product(), n], name=SIGNS[t.text])"), ('a, b = x[2]; sign =', 'b, a = x[2]; sign =')]),
 ('< and > exchanged, in reader and writer alike', [("'<': (0, True)", "'<': (2, True)"), ("'>': (2, True)", "'>': (0, True)")]),
 ('>= read as <=', [("'>=': (0, False)", "'>=': (2, False)")]),
 ('a hidden character passes in a comment', [("            if c != ' ' and unicodedata", "            if '#' not in line and c != ' ' and unicodedata")]),
 ('lines are split as Python does it', [("text.replace('\\r\\n', '\\n').split('\\n')", 'text.splitlines()')]),
 ('the column of else is not looked at', [('if t.first and t.col != s.col and t.col != after_else:', 'if False:')]),
 ('the column of the next line is not looked at', [('if t.col != s.col: refuse(t.line, f\'this line belongs', 'if False: refuse(t.line, f\'this line belongs')]),
 ('two names for one value pass', [("if v in self.labels: refuse(line, f'{k} and", "if False: refuse(line, f'{k} and")]),
 ('guards of one definition are not counted', [("guards[0] += 1; name = n.label or f'{pos}-if{guards[0]}'", "name = n.label or f'{pos}-if1'")]),
 ('one site used twice becomes two sites', [("if own[0] and own[0] == own[1]:", 'if False:')]),
 ('the content of a branch is numbered by its case, not by its place', [("e = {**env, b: [f'{name}.b{i}']}", "e = {**env, b: [f'{name}.b{n.arms[i][0]}']}")]),
 ('the order of the sites is lost', [("if f in mine and list(mine[f]['sites']) != list(d['sites'])", 'if False')]),
]
def trial(item):
    what, changes = item; text = good
    for a, b in changes:
        assert text.count(a) == 1, (what, text.count(a), a); text = text.replace(a, b)
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d); (root / 'tool').mkdir(); (root / 'checks').mkdir(); (root / 'tool/loomtext.py').write_text(text)
        for p in here.glob('*.py'): (root / 'checks' / p.name).write_bytes(p.read_bytes())
        found = []
        for name, args in (('by_hand', []), ('wrong', []), ('there_and_back', [sys.argv[1]]), ('there_and_back', ['draw', '0', '120'])):
            p = subprocess.run([sys.executable, '-B', str(root / 'checks' / (name + '.py')), *args], capture_output=True, text=True)
            if p.returncode: found.append(name + (' ' + ('draw' if args[0] == 'draw' else 'shelf') if args else ''))
    return what, found
with cf.ThreadPoolExecutor(4) as pool: rows = list(pool.map(trial, [('no fault', []), *FAULTS]))
assert rows[0][1] == [], rows[0]
for what, found in rows: print(f'{what}: {", ".join(found) or ("all checks pass" if what == "no fault" else "NOT NOTICED")}')
print(sum(bool(f) for _, f in rows[1:]), 'of', len(FAULTS), 'faults noticed'); sys.exit(any(not f for _, f in rows[1:]))
