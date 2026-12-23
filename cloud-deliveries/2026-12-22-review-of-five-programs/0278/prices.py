"""Prices n=0..5 and results, own meter against the reference evaluator and against REPORT's table. usage: prices.py [canonical5]"""
import sys, time; sys.path[:0] = ['.', '../shared']; from common import *; import refrun
R = {'canonical': [(1,1127,78,234),(1,1643,108,311),(2,5349,345,953),(4,34866,2234,6042),(11,406938,26284,67457),(34,8120544,532435,1294843)],
 'burnside': [(1,817,56,173),(1,1333,86,250),(2,4200,269,719),(4,21087,1359,3414),(11,145639,9644,22046),(34,1193472,80803,170226)],
 'certify': [(1,1267,87,259),(1,1783,117,336),(2,5646,365,1002),(4,29469,1892,5008),(11,252731,16364,40766),(34,2916769,193506,447289)]}
for arm in ARMS:
    exe = build(arm); names = list(doc(arm)['program']['definitions'])
    for n in range(6):
        t = time.time(); m = next(meter(exe, [valid(arm, n)], names)); mine = m['result'], m['W'], m['C'], m['paid']; t = time.time() - t
        d = with_input(arm, valid(arm, n), m['W'] ); d['grant']['C'] = m['C']; t2 = time.time()
        e = refrun.run(REF, d); ev = e.get('result'), e['W'], e['C'], e['paid']; t2 = time.time() - t2
        print(arm, n, 'meter', mine, '%.2fs' % t, '| evaluator', ev, e.get('ending'), e.get('error', ''), '%.1fs' % t2, '| report equal:', mine == R[arm][n], '| evaluator equal:', ev == mine, flush=True)
