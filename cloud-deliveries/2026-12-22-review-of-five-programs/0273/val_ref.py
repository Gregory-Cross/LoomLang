"""Validate own meter against the reference evaluator on the 0264 raw program with other graphs."""
import sys, json; sys.path.insert(0, '.'); sys.path.insert(0, '/home/user/LoomLang/cloud-deliveries/2026-12-22-review-of-five-programs/shared')
import refrun; from meter import Meter; from graphs import *
REF = S+'ref/ref'
cases = [('G0', []), ('G1', labelled(1, 0)), ('K2', labelled(2, 1)), ('G4-37', labelled(4, 37)), ('G5-1023', labelled(5, 1023)), ('P5', paley(5)), ('P17', paley(17))]
cases += [('gnp%d-%d' % (n, s), gnp(n, p, s)) for n, p, s in ((7, .5, 1), (10, .3, 2), (12, .8, 3), (14, .5, 4), (16, .9, 5), (17, .5, 6), (17, .2, 7))]
bad = 0
for name, A in cases:
    d = with_graph(RAW, A, start='val-'+name)
    m = Meter(d); r = m.run(); e = refrun.run(REF, d)
    NM = {'top.entry':'entry','local.read':'local','literal.read':'literal','call.ordinary':'call','tuple.form':'tuple','case.form':'case','get.inside':'get','length.tuple':'length'}
    mine = {NM.get(k, k): v for k, v in m.ev.items()}
    ok = e.get('ending') == 'return' and e['result'] == r and (e['W'], e['C'], e['paid']) == (m.W, m.C, m.paid) and dict(e['events']) == mine and all(e['work'][k] == m.work[j] for j, k in NM.items() if j in m.work)
    bad += not ok
    print(name, len(A), 'mine', r, m.W, m.C, m.paid, '| ref', e.get('ending'), e.get('result'), e['W'], e['C'], e['paid'], 'AGREE' if ok else 'DIFFER', e.get('error', ''))
print('cases', len(cases), 'differ', bad)
