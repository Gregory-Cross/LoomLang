import csv,json,statistics
from pathlib import Path
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
rows=[json.loads(x) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for x in p.read_text().splitlines()]
prior=next((D.parent/'inputs/dot-deliveries').iterdir())
old={}
for p in sorted(prior.glob('RUNS-*.csv')):
    for row in csv.DictReader(p.open()):
        x=int(row['x']);args=[x] if not row['y'] else [x,int(row['y'])]
        if max(map(abs,args))<=6:old[(row['operation'],*args)]=(int(row['W']),int(row['C']))
names={'add':'zadd','sub':'zsub','cmp':'zcmp','mul':'zmul','div':'zdiv','neg':'neg','size':'abs'}
pricecells=defaultdict(list)
for r in rows:
    if r['cohort']=='small' and r['op'] in names:
        o=old[(names[r['op']],*r['args'])]
        pricecells[r['op']].append((r['W'],r['C'],*o))
out={}
for op,vs in pricecells.items():
    out[op]={'count':len(vs),'new_sum':[sum(x[i] for x in vs) for i in (0,1)],'old_sum':[sum(x[i] for x in vs) for i in (2,3)],'W_new_less_equal_more':[sum((x[0]>x[2])-(x[0]<x[2])==c for x in vs) for c in (-1,0,1)],'C_new_less_equal_more':[sum((x[1]>x[3])-(x[1]<x[3])==c for x in vs) for c in (-1,0,1)]}
d={(r['cohort'],*r['args']):r for r in rows if r['op']=='div'}
v1={(r['cohort'],*r['args']):r for r in json.load(open('CHECKER-V1.json'))}
checks=[];classes=defaultdict(Counter)
for r in rows:
    if r['op']=='check' and r['cohort']!='bad-claim':
        q=d[(r['cohort'],*r['args'][:2])];old=v1[(r['cohort'],*r['args'])]
        cell={'cohort':r['cohort'],'args':r['args'],'div':[q['W'],q['C']],'check_v1':old['checker_v1'],'check_v2':[r['W'],r['C']]}
        checks.append(cell);c=classes[r['cohort']]
        c['W_less' if r['W']<q['W'] else 'W_eq' if r['W']==q['W'] else 'W_more']+=1
        c['C_less' if r['C']<q['C'] else 'C_eq' if r['C']==q['C'] else 'C_more']+=1
        c['both_strictly_less' if r['W']<q['W'] and r['C']<q['C'] else 'not_both']+=1
        c['V1_W_more' if old['checker_v1'][0]>r['W'] else 'not_V1_W_more']+=1
print('Small old/new:',json.dumps(out,indent=2))
print('Checker comparative:',json.dumps(classes,indent=2))
(D/'PRICE-COMPARISON.json').write_text(json.dumps({'old_new_small':out,'checker_counts':classes,'checker_rows':checks},indent=1)+'\n')
