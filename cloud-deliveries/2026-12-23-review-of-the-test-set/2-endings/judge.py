# judge.py REASONS ANSWERS : where an answer differs from what the page's list expects
import json,sys
R=[json.loads(l) for l in open(sys.argv[1])]; A={r['name']:r for r in map(json.loads,open(sys.argv[2]))}
def ok(e,o,a):
    x=a['ending']
    if e in('return','failure','cut work','cut construction'): return x==e
    if e=='interruption': return x.startswith('stop ')
    if e.startswith('pre-entry'): return x=='report' and a['report']['cause']==e.split()[1]
    if e=='exit 2 document' or e=='exit 2': return x=='document error'
    if e.startswith('exit 2 count'): return x==e.split()[-1]+' grounds'
    if e=='exit 2 before entry': return x=='analysis as operand'
    raise SystemExit(e)
bad=0
for r in R:
    if r['id'] not in A: print('NOT RUN',r['id']); continue
    for o in ('ordinary','linked-exact'):
        a=A[r['id']][o]; e=r['expect']
        if r['observer']=='linked-exact' and o=='ordinary': e='return'
        if not ok(e,o,a): bad+=1; print(r['id'],o,'| expects',e,'| found',a['ending'],a['words'][:140],a.get('report',{}).get('cause',''))
print(len(R),'reasons,',bad,'answers differ')
