"""Evaluator: (1) a number program (arm B) is refused; (2) truth-raw (E3 today) runs, totals vs own meter and vs raw; (3) planted faults."""
import sys, json, copy; sys.path.insert(0, '.'); sys.path.insert(0, '/home/user/LoomLang/cloud-deliveries/2026-12-22-review-of-five-programs/shared')
import refrun, meter; from meter import Meter; from graphs import *; from progs import *
REF = S+'ref/ref'
for arm in ('B',):
    d = with_graph(mask_prog(arm), paley(5), rows='mask'); e = refrun.run(REF, d)
    print('number program', arm, 'exit', e['exit'], 'ending', e.get('ending'), 'error', e.get('error'), 'other', e.get('other'))
d = with_graph(cursor_prog(), upper(paley(5)), rows='mask'); e = refrun.run(REF, d); print('number program D exit', e['exit'], e.get('error'), e.get('other'))
json.dump(with_graph(truth_raw(), paley(13), rows='truth'), open('truth-raw-paley13.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for name, A in (('P5', paley(5)), ('P13', paley(13)), ('P17', paley(17)), ('gnp17-6', gnp(17, .5, 6)), ('G5-1023', labelled(5, 1023))):
    d = with_graph(truth_raw(), A, rows='truth', start='truth-'+name); m = Meter(d); r = m.run(); e = refrun.run(REF, d)
    raw = refrun.run(REF, with_graph(RAW, A, start='raw-'+name))
    print('truth-raw', name, 'ref', e.get('ending'), e.get('result'), e['W'], e['C'], e['paid'], '| mine', r, m.W, m.C, m.paid,
          'AGREE' if (e['result'], e['W'], e['C'], e['paid']) == (r, m.W, m.C, m.paid) else 'DIFFER', '| raw ref W,C', raw['W'], raw['C'], 'saving W %d' % (raw['W']-e['W']))
# planted faults
d = with_graph(truth_raw(), paley(13), rows='truth')
for nm, w, c in (('W-1', 1, 0), ('C-1', 0, 1)):
    x = refrun.run(REF, dict(d, grant={'W': 13601-w, 'C': 763-c})); print('planted grant', nm, x.get('ending'))
x = refrun.run(REF, dict(d, grant={'W': 13601, 'C': 763})); print('exact grant', x.get('ending'))
orig = meter.nat
def bad(op, x, y):
    z, w, c = orig(op, x, y); return (z, w+1, c) if op == 'compare' else (z, w, c)
meter.nat = bad; m = Meter(with_graph(RAW, paley(5))); m.run(); print('planted meter fault (compare +1 W): mine', m.W, 'vs ref 2002 ->', 'caught' if m.W != 2002 else 'MISSED')
meter.nat = orig
A = paley(13); A[0][1] = A[1][0] = 1 - A[0][1]
m = Meter(with_graph(RAW, A)); r = m.run(); print('planted graph fault (one edge flipped in P13): W', m.W, '!= 17101' if m.W != 17101 else 'MISSED', 'result', r)
