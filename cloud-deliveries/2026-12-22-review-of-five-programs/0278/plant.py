"""Planted faults for the price check: a wrong coefficient in the meter must show, and so must a grant one short. usage: plant.py"""
import sys; sys.path[:0] = ['.', '../shared']; import common; from common import *; import refrun
d = doc('certify'); names = list(d['program']['definitions']); x = valid('certify', 3); e = refrun.run(REF, with_input('certify', x)); true = e['W'], e['C'], e['paid']; H = common.C_HEAD
f = lambda exe: (lambda r: (r['W'], r['C'], r['paid']))(next(meter(exe, [x], names)))
print('meter as is', f(build('certify')) == true)
for a, b in ('3*(m+1)', '2*(m+1)'), ('PAY(2+b(i->x),0)', 'PAY(1+b(i->x),0)'), ('(a==c?2*a:0),2)', '(a==c?2*a:0),1)'):
    assert a in H; common.C_HEAD = H.replace(a, b, 1); print('planted', a, '->', b, ': equal to the evaluator?', f(build('certify', None, 'plant')) == true)
for w, c in (0, 0), (1, 0), (0, 1): d = with_input('certify', x); d['grant'] = {'W': true[0]-w, 'C': true[1]-c}; print('grant short by', (w, c), '->', refrun.run(REF, d)['ending'])
