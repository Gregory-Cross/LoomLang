"""faults.py LEAN SRC OK NEWDIR : plant one fault at a time in the contributor's DEFINITIONS (their own wrong files only test single values), compile that
file and all that follow. OK has the .olean files of the right sources. Every fault must be found once in its file."""
import os, pathlib, shutil, subprocess, sys
lean, src, ok, new = sys.argv[1], *map(pathlib.Path, sys.argv[2:5])
FILES = 'BitDigits Product Division Counts Buffer BooleanSteps ShiftSteps ColumnCount DivCounted DivSizing Prices'.split()
F = [  # name, file, old, new, how many places, expected
 ('nothing changed', 'Prices', 'namespace PriceRows', 'namespace PriceRows ', 1, 'passes'),
 ('and/or/xor: a visit is not recorded', 'BooleanSteps', '(z.1,(r+1)::z.2)', '(z.1,z.2)', 1, 'refused'),
 ('product: a pair is not counted', 'ColumnCount', '(sum+x*atN ys (k+1)) (steps+1)', '(sum+x*atN ys (k+1)) steps', 1, 'refused'),
 ('division: subtraction is not counted', 'DivCounted', 'z.2+c.2+t.2+1)', 'z.2+c.2+1)', 1, 'refused'),
 ('division: equal is taken as less', 'DivCounted', 'if c.1 = .lt then ((false', 'if c.1 ≠ .gt then ((false', 1, 'refused'),
 ('division: padding the divisor is counted', 'DivCounted', 'initial.2+qr.2+r.2)', 'initial.2+(load B y).2+qr.2+r.2)', 1, 'refused'),
 ('shl: zeros are not counted', 'ShiftSteps', '(z.1++c.1,q.2++ztest x++z.2++c.2)', '(z.1++c.1,q.2++ztest x++c.2)', 1, 'refused'),
 ('price of mul one column short', 'Prices', '2*(a*b+(a+b))', '2*(a*b+(a+b))-1', 1, 'refused'),
 ('price of shr one less', 'Prices', 'then 1 else b+R⟩', 'then 1 else b+R-1⟩', 1, 'refused'),
 ('price of long division 2B for 3B', 'Prices', '2*K*(3*B+1)', '2*K*(2*B+1)', 1, 'refused'),
 ('price: alpha := 0 in every row', 'Prices', '⟨a+b,', '⟨0,', 8, 'passes'),
 ('price: T := 0 in and/or/xor/shl/shr', 'Prices', '4*bits', '0*bits', 4, 'passes'),
 ('price: T := 0 in short and long division', 'Prices', ['8*bits', 'B+0*bits (2*(a+b+2))'], ['0*bits', '0'], [3, 1], 'passes')]
bad = 0
for i, (name, file, old, neu, count, want) in enumerate(F):
    d = new / str(i); d.mkdir(parents=True); k = FILES.index(file)
    for f in FILES[:k]: shutil.copy(ok / f'{f}.olean', d)
    for f in FILES[k:]: shutil.copy(src / f'{f}.lean', d)
    t = (d / f'{file}.lean').read_text()
    for o, n, c in zip(*[(v if isinstance(v, list) else [v]) for v in (old, neu, count)]):
        assert t.count(o) == c, (name, t.count(o)); t = t.replace(o, n)
    (d / f'{file}.lean').write_text(t); got = 'passes'
    for f in FILES[k:]:
        p = subprocess.run([lean, '-o', d / f'{f}.olean', d / f'{f}.lean'], env=os.environ | {'LEAN_PATH': str(d)}, capture_output=True, text=True, timeout=120)
        if p.returncode:
            line = int(next(l for l in p.stdout.splitlines() if 'error' in l).split('.lean:')[1].split(':')[0])
            thm = [l.split()[1] for l in (d / f'{f}.lean').read_text().splitlines()[:line] if l.startswith('theorem ')][-1]; got = f'refused'; name += f'  [{f}.lean, {thm}]'; break
    bad += got != want; print(f'{got:8}', '' if got == want else f'(expected: {want})', name, flush=True)
sys.exit(bad > 0)
