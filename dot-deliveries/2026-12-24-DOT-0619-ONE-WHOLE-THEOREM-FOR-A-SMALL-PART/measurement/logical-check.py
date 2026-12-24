"""Compare abstract logical record obligations with actual wire in memory only.
Public output: aggregate counters; never event bodies or per-event values.
"""
import json,pathlib,collections,importlib.util,hashlib
d=pathlib.Path(__file__).parent
# R1 transport helper definitions only; never execute its panel on import.
src=(d/'compare-r1.py').read_text().split("out=d/'RESULTS.jsonl'")[0]
g={'__file__':str(d/'compare-r1.py')};exec(src,g)
actual=g['actual']
h=lambda x:hashlib.sha256(x).hexdigest()
c=collections.Counter();mismatch=[]
def check(label,v):
 c[label+'_total']+=1
 c[label+'_match']+=int(bool(v))
def widths(n):return max(1,n.bit_length())
def interval(v):
 if v.get('kind')=='set':
  return min(v['members']),max(v['members'])
 if v.get('kind')=='interval':
  return v['lower'],v['upper']
 raise ValueError('width form')
for forecast in json.loads((d/'FORECAST.json').read_text()):
 raw=(d/'starts'/(forecast['name']+'.json')).read_bytes();assert h(raw)==forecast['sha256']
 doc=json.loads(raw);s=doc['program']['definitions']['d']['sites']
 def leaf(k):
  node=s[k];return 'x' if node[0]=='local' else node[1]
 refs=[leaf('a'),leaf('b')]
 x,y=(doc['pool'][r] for r in refs);a,b=widths(x),widths(y);m=max(a,b);p=widths(2*(a+b+2));w=a+b+3*(m+1)+4*p;co=widths(x+y)
 kind=[('entry','entry',1,0),('a',s['a'][0],1,0),('b',s['b'][0],1,0),('r','add',w,co)]
 for obs in ('ordinary','linked-exact'):
  ec,record,err=actual(raw,'0619/'+doc['start'],obs)
  check('whole_exit',ec==0 and not err)
  rs=[json.loads(v) for v in record.splitlines()]
  rows=rs[:-1];end=rs[-1]
  check('private_event_shape',all(z.get('kind')=='private-event' for z in rows) and end.get('kind')=='public-projection')
  before=[doc['grant']['W'],doc['grant']['C']];schedule=doc['context']['schedule'];paid_count=0;seen=0;endtype='returned'
  for i,(site,event,qw,qc) in enumerate(kind):
   t=schedule if isinstance(schedule,dict) and schedule.get('selection')==['d',site,1] else None
   after=t['after'] if t else None
   # Priority: before quote stop; work cut; cons cut; hold stop; commit stop; otherwise continue.
   if after=='before-quote':status='before-quote'
   elif before[0]<qw:status='work'
   elif before[1]<qc:status='construction'
   elif after=='hold':status='hold'
   elif after=='commit':status='commit-stop'
   else:status='commit'
   if i>=len(rows):check('event_presence',False);break
   seen+=1;e=rows[i];check('event_presence',True)
   check('site_visit_row',e.get('definition')=='d' and e.get('occurrence')==site and e.get('visit')==1 and e.get('event')==event)
   check('pre_balance',e.get('balances_before')==before)
   paid=status in ('commit','commit-stop')
   debit=[qw,qc] if paid else [0,0]
   check('paid_event',e.get('event_debit')==debit and ('commit'in e['terminal'])==paid)
   prefix_after=paid_count+int(paid)
   check('prefix_count',e.get('committed_prefix_before')==paid_count and e.get('committed_prefix_after')==prefix_after)
   paid_count=prefix_after;before=[before[k]-debit[k] for k in range(2)]
   check('settled_balance',e.get('settled')==before)
   if event=='add' and status!='before-quote':
    op=e.get('source',{}).get('operands',[])
    # Values recover from source-bound pool labels; no event body leaves this process.
    check('ordered_operands',[r.get('reference') for r in op]==refs)
   if status in ('work','construction'):
    stop=e['terminal'].get('stop',{});check('refusal_site_axis',stop.get('definition')=='d' and stop.get('occurrence')==site and stop.get('visit')==1 and stop.get('axis')==status)
    # Compare abstract requested-work and symbolic width bounds, not whole wire.
    req=e.get('requested');check('refusal_work',isinstance(req,list) and req[0]==qw)
    if event=='add' and status=='work':
     ws=next((i.get('width_evidence',{}).get('possible_widths') for i in e.get('fragments',[]) if 'width_evidence'in i),None)
     expect=(m+1,m+1) if a==b and a>=2 else (m,m+1)
     check('refusal_width_bound',ws is not None and interval(ws)==expect)
    else:
     check('refusal_width_bound',isinstance(req,list) and req[1]==qc)
   if status in ('before-quote','hold','commit-stop'):
    stop=e['terminal'].get('stop',{});expected_after={'before-quote':'before-quote','hold':'hold','commit-stop':'commit'}[status]
    check('interrupt_site_edge',stop.get('definition')=='d' and stop.get('occurrence')==site and stop.get('visit')==1 and stop.get('after')==expected_after and stop.get('cause')==t['cause'])
    check('interrupt_outstanding',stop.get('outstanding_at_stop')==([qw,qc] if status=='hold' else [0,0]))
   if status!='commit':
    endtype=status;break
  check('event_count',seen==len(rows))
  check('final_balance',before==[doc['grant']['W']-forecast['paid'][0],doc['grant']['C']-forecast['paid'][1]])
  check('commit_count',paid_count==forecast['count'])
  c['offers']+=1
print(json.dumps(dict(sorted(c.items())),indent=2))
