"""Thirty-three desk-derived prefixes (no Lean execution). Compare only order, charges, end and linked sample."""
import gzip,json,pathlib,sys
p=pathlib.Path(sys.argv[1])
records={}
with gzip.open(p/'records.jsonl.gz','rt') as f:
 for line in f:
  n,o,s=json.loads(line)
  records[n,o]=[json.loads(z) for z in s.split("\n") if z.strip()]
base=[('d','entry',1,1,0),('d','b',1,1,0),('d','a',1,1,0),('f','x',1,1,0),('d','c',1,4,2),('d','i',1,1,0),('d','l',1,2,1),('d','g1',1,1,0),('d','g2',1,1,0),('d','g',1,3,0),('d','m1',1,1,0),('d','m1',2,1,0),('d','s',1,28,1),('d','o1',1,1,0),('d','o1',2,1,0),('d','o',1,28,2),('d','x',1,13,6)]
# Manually derived from literal program shared by modes: five fields (case,1,2,0,order), h=1+1+2+1+1, +6 =12.
base[-1]=('d','x',1,12,6)
tests=[]
for label,idx in [('entry',0),('local',1),('case',4),('literal',5),('length',6),('get',9),('sub',12),('compare',15)]:
 for phase in ['before-quote','commit','hold']:
  n=f'stop-{phase}-at-{label}'
  if label=='entry' and phase=='hold': continue
  if not (p/'documents'/f'{n}.json').exists(): continue
  tests.append((n,base,idx,phase))
tests += [('stop-commit-at-call',base,2,'commit'),('stop-hold-at-tuple',base,16,'hold')]
add=[('d','entry',1,1,0),('d','l',1,1,0),('d','z',1,1,0),('d','w',1,1,0),('d','y',1,28,2)]
tests += [('stop-before-quote-at-an-add',add,4,'before-quote'),('stop-hold-at-an-add',add,4,'hold')]
second=[('d','entry',1,1,0),('d','c',1,1,0),('d','b',1,1,0),('f','z',1,1,0),('f','y',1,3,2),('d','a',1,3,2),('d','x',1,1,0),('f','z',2,1,0),('f','y',2,3,2)]
tests += [('stop-before-quote-at-the-second-visit',second,8,'before-quote'),('stop-commit-at-the-second-visit',second,8,'commit')]
tests += [('stop-hold-at-the-entry',[('d','entry',1,1,0)],0,'hold')]
tests += [('stop-commit-at-an-add-with-its-exact-price',[('d','entry',1,1,0),('d','n1',1,1,0),('d','n2',1,1,0),('d','n0',1,24,1)],3,'commit')]
out=[]
for n,trace,i,phase in tests:
 d=json.loads((p/'documents'/f'{n}.json').read_text())
 sel=tuple(d['selection']);init=(d['grant']['W'],d['grant']['C'])
 assert tuple(d['context']['schedule']['selection'])==trace[i][:3],n
 seq=trace[:i+(phase=='commit')]
 bal=[init[0]-sum(t[3] for t in seq),init[1]-sum(t[4] for t in seq)]
 selected=next((j for j,t in enumerate(seq) if t[:3]==sel),None)
 sample=[[0,0],bal] if selected is None else [list(seq[selected][3:]),[init[0]-sum(t[3] for t in seq[:selected+1]),init[1]-sum(t[4] for t in seq[:selected+1])]]
 outstanding=list(trace[i][3:]) if phase=='hold' else [0,0]
 rr=records[n,'ordinary']
 rseq=[(x['definition'],x['occurrence'],x['visit'],*x['event_debit']) for x in rr if x['kind']=='private-event' and 'commit' in x['terminal']]
 last=next(x['terminal']['stop'] for x in reversed(rr) if x['kind']=='private-event' and 'stop' in x['terminal'])
 p2=records[n,'linked-exact'][-1]['projection']
 checks={'order_price':rseq==seq, 'balances':next(x['settled'] for x in reversed(rr) if x['kind']=='private-event')==bal,'end':last['after']==phase and [last['definition'],last['occurrence'],last['visit']]==list(trace[i][:3]) and last['outstanding_at_stop']==outstanding,'sample':[p2['selected_debit'],p2['available']]==sample}
 out.append(dict(name=n,trace=seq,balance=bal,phase=phase,outstanding=outstanding,sample=sample,checks=checks))
 if not all(checks.values()): print(n,checks,'manual',seq,bal,outstanding,sample,'actual',rseq,last,p2, file=sys.stderr)
# 3 refusal cases, derive exact rows. 
for n,seq,place,axis,req,deficit,bal in [
 ('cut-of-work-at-a-local',[('d','entry',1,1,0)],'x','work',[1,0],[1,0],[0,0]),
 ('cut-of-work-at-a-literal',[('d','entry',1,1,0)],'x','work',[1,0],[1,0],[0,9]),
 ('cut-of-construction-in-a-tuple',[('d','entry',1,1,0),('d','y',1,1,0)],'x','construction',[3,2],[0,1],[7,1]),
]:
 rr=records[n,'ordinary'];rseq=[(x['definition'],x['occurrence'],x['visit'],*x['event_debit']) for x in rr if x['kind']=='private-event' and 'commit' in x['terminal']]
 e=next(x for x in reversed(rr) if x['kind']=='private-event');s=e['terminal']['stop']
 checks={'order_price':rseq==seq,'balances':e['settled']==bal,'end':s['axis']==axis and s['occurrence']==place and e['requested']==req and e['deficits']==deficit}
 out.append(dict(name=n,trace=seq,balance=bal,axis=axis,requested=req,deficit=deficit,checks=checks))
for n in ['a-grant-of-2-to-the-128-pays-one','white-space-after-the-document','a-stop-that-is-never-reached-changes-nothing','a-choice-name-may-be-empty']:
 d=json.loads((p/'documents'/f'{n}.json').read_text()); W,C=d['grant']['W'],d['grant']['C']
 seq=[('d','entry',1,1,0),('d','x',1,1,0)]
 rr=records[n,'ordinary'];rseq=[(x['definition'],x['occurrence'],x['visit'],*x['event_debit']) for x in rr if x['kind']=='private-event' and 'commit' in x['terminal']]
 p2=records[n,'linked-exact'][-1]['projection']
 bal=[W-2,C];sample=[[1,0],[W-1,C]]
 checks={'order_price':rseq==seq,'balances':next(x['settled'] for x in reversed(rr) if x['kind']=='private-event')==bal,'end':rr[-1]['projection']['result']==1,'sample':[p2['selected_debit'],p2['available']]==sample}
 out.append(dict(name=n,trace=seq,balance=bal,result=1,sample=sample,checks=checks))
print(json.dumps(out,indent=2))
print('Cases',len(out),'all checks',sum(all(r['checks'].values()) for r in out),file=sys.stderr)
