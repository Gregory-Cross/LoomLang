"""Compare original report values; don't infer unobserved equality from source."""
import json,pathlib,sys
q=pathlib.Path(__file__).resolve().parent.parent
out=q/'delivery'
hist={x['rule']:x for x in map(json.loads,(q/'inputs/cloud-deliveries/2026-12-23-long-runs/results/rules.jsonl').read_text().splitlines())}
def read(p):
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
orig=read(out/'ORIGINAL.jsonl');small=read(out/'SMALL.jsonl')
print('# Replay of the original rule family\n')
print('SOURCE: exact original source parameters for first panel; second panel N=100/graph12. Original report provides line and byte counts, aggregate paid W/C and start lengths; no original stream SHA. Exact numerical agreement below does not assert byte-for-byte stream equality with the cloud run.\n')
print('|Rule|Original recorded pair / current start bytes|Current lines|Current stream bytes|Current W/C|Compared fields (10 per pair)|Smaller N=100/graph12 bytes|')
print('|---|---|---|---|---|---|---|')
total=matches=full=0
for name,ref in hist.items():
    ds=[x for x in orig if x['rule']==name];ss=[x for x in small if x['rule']==name]
    m=t=0
    for a in ds:
        i=a['arm']
        if not a['correct']:continue
        for k,v in [('lines',a['lines']),('bytes',a['bytes']),('start',a['start_bytes']),('work',None if a['paid'] is None else a['paid'][0]),('construction',None if a['paid'] is None else a['paid'][1])]:
            t+=1;m+=ref[k][i]==v
    matches+=m;total+=t;full+=len(ds)==2 and all(a['correct'] for a in ds)
    print('|'+ '|'.join([name,str(ref['start'])+' / '+str([a['start_bytes'] for a in ds]),str([a['lines'] for a in ds]),str([a['bytes'] for a in ds]),str([a['paid'] for a in ds]),f'{m}/{t}',str([a['bytes'] for a in ss])])+'|')
print(f'\nOriginal successful pairs: {full}/{len(hist)}. Matching compared scalar fields: {matches}/{total}. Unfinished arms never counted as matching.')
print('At smaller sizes compare only completed pairs, not timeout prefixes.')
print('\n|Rule|Original savings %|Smaller savings %|')
print('|---|---:|---:|')
def pct(ds):
    if len(ds)!=2 or not all(x['correct'] for x in ds):return 'NOT RUN'
    a,b=ds
    return f"{100*(a['bytes']-b['bytes'])/a['bytes']:.3f}"
for name in hist:
    print('|'+name+'|'+pct([x for x in orig if x['rule']==name])+'|'+pct([x for x in small if x['rule']==name])+'|')
