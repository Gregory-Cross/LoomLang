"""Independent reader of stored complete records: sum debits rather than trust final paid pair.
Checker keeps only public projection, event count and aggregate pair."""
import pathlib,gzip,json,sys,hashlib,collections
q=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(q/'delivery/contrib/second-set-public'))
from oracle import extract
fr=q/'inputs/compiler/m2/editions/E3/tests'
def independent(raw):
    w=c=event_count=0;end=None
    # Split only on literal LF: Unicode separator characters are part of strings.
    assert raw.endswith(b'\n')
    for b in raw.split(b'\n')[:-1]:
        j=json.loads(b)
        if j['kind']=='private-event':
            event_count+=1;cost=j['event_debit'];w+=cost[0];c+=cost[1]
        if j['kind'] in ('pre-entry','public-projection'):end=j
    assert end is not None
    if end['kind']=='pre-entry':return {'ending':'pre-entry','report':end['report'],'events':0}
    p=end['projection']; out={'events':event_count,'paid':[w,c]}
    for k in ('selected_debit','available'):
        if k in p:out[k]=p[k]
    kinds=[k for k in ('result','failure','stop') if k in p];assert len(kinds)==1
    k=kinds[0];out[k]=p[k]
    out['ending']={'result':'returned','failure':'failed','stop':'cut' if 'axis' in p.get('stop',{}) else 'interrupted'}[k]
    return out
rows={}
for l in (fr/'expected.jsonl').read_text().splitlines():
 r=json.loads(l);rows[r['name']]=r
count=collections.Counter()
with gzip.open(fr/'records.jsonl.gz','rt') as f:
 for l in f:
    n,o,s=json.loads(l);b=s.encode(); assert hashlib.sha256(b).hexdigest()==rows[n]['answers'][o]['sha256']
    try:
        aa=independent(b);bb=extract(b.splitlines(keepends=True))[0]
        count['MATCH' if aa==bb else 'DIFFERENT']+=1
    except Exception as e:count[type(e).__name__]+=1
print(dict(count))
