"""Same R1 seeds, supplementary accounting; no new model variant."""
import csv,hashlib,json
from collections import Counter
from maker import make,wire
from model import run
from static_check import validate
end_prefix=Counter(); marks=Counter()
with open('REFUSALS.tsv','w') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['seed','static_disposition','document_sha256'])
    for seed in range(10000):
        d,e=make(seed);b=wire(d);s=validate(d,b);r=run(d)
        n=sum(x['status']=='commit' for x in r['events'])
        # A commit-stop keeps its charge even though the event status is commit.
        end_prefix[min(n,2)]+=1
        if s!='admitted-candidate':w.writerow([seed,s,hashlib.sha256(b).hexdigest()])
        if 'order:0' in r['reach']:marks['potential_order_0']+=1
        if 'order:1' in r['reach']:marks['potential_order_1']+=1
        if 'order:2' in r['reach']:marks['potential_order_2']+=1
        if r['status']=='return':
            for k in ('order:0','order:1','order:2'):
                if k in r['reach']:marks['funded_return_'+k]+=1
        if r['status']=='stop:before-quote':
            event=r['events'][-1];assert event['status']=='before-quote'
            assert event['prefix']==r['paid']
            marks['before_quote_checks']+=1
print(json.dumps({'commit_prefix_min_2':dict(end_prefix),'order_and_phase':dict(marks)},indent=2))
