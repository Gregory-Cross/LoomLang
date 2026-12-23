"""usage: plant.py AUTHOR   The sweeps must fail when a guard is gone: each part of small_boxes.py run on a broken program."""
import subprocess, tempfile
from guards import *
for part, d, s, w in (('cheat', 'triScan', 'q33', '0->1'), ('cheat', 'weightScan', 'q31', '0->1'), ('point', 'pointProof', 'q15', '1->0'), ('point', 'symScan', 'q8', '0->1'), ('mutate', 'positiveProof', 'q142', '0->1'), ('complete2', 'ladder', 's53', '1->2'), ('complete3', 'mixed', 's0', '1->2'), ('large', 'triScan', 'q33', '0->1'), ('large', 'weightScan', 'q31', '0->1'), ('large', 'weightScan', 'q21', '0->2')):
    q = mutate(d, s, w)
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(t + '/reader'); r = dict(RAW, program=q); json.dump(q, open(t + '/PROGRAM.json', 'w')); json.dump(r, open(t + '/reader/PD.json', 'w'))
        for f in ('BLOCKS.json', 'FORMS.json', 'SCALE-PROBES.jsonl'): os.symlink(os.path.abspath(AUTHOR + '/' + f), t + '/' + f)
        name, args = ('large_and_price.py', ['1', '120']) if part == 'large' else ('small_boxes.py', [part, '0', '1'])
        o = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), name), t] + args, capture_output=True, text=True).stdout.splitlines()
    print(part, 'without', d, s, w, '|', o[-1], '|', next((l for l in o if l.startswith('FAULT')), 'no fault line')[:160], flush=True)
