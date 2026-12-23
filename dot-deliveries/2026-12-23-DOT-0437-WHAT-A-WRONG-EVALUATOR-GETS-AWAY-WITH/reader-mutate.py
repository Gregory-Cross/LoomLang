"""Execute the independent hypotheses as conditional first-visible-wire edits.
A match witnesses detectability of the specified record effect, not the hidden implementation fault."""
import json,pathlib,base64,copy,hashlib,collections
from run import module,bounded,mutants,read_docs,jline
from reader_faults import hit
P=pathlib.Path(__file__).resolve().parent
def change(r,raw,obs,rc,b):
 rows=[json.loads(x)for x in b.split(b'\n')if x];ev=[x for x in rows if x['kind']=='private-event'];calls={x['committed_prefix_after']:x for x in ev if x['event']=='call'and x['debit_attempted']}
 if r=='R20':return 2,b''
 empties=[]
 for x in ev:
  fr={f['phase']:f for f in x['fragments']};q=fr.get('Quote',{});s=fr.get('Stage',{});t=x.get('event');ops=x.get('source',{}).get('operands',[])
  done=False
  if r=='R01'and t=='entry'and x.get('activation')is None:x['activation']=1;done=True
  if r=='R02'and t=='add'and len(ops)==2 and ops[0].get('site')==ops[1].get('site')and ops[0].get('paid_event')!=ops[1].get('paid_event'):ops.pop();done=True
  if r=='R03'and t=='add'and 'natural_add_price'in q and q['natural_add_price']['R']>q['natural_add_price']['m']:q['natural_add_price']['R']=q['natural_add_price']['m'];done=True
  if r=='R04'and t=='sub'and s.get('natural')==0 and 'SizePass'in fr:
   vals=[sum(y['digit']<<y['index']for y in fr['SizePass']['digit_reads']if y['position']==i)for i in(1,2)]
   if vals[0]<vals[1]:s['natural']=vals[0]-vals[1];done=True
  if r=='R05'and (q.get('natural_add_price')or q.get('natural_sub_price'))and fr.get('WorkCheck',{}).get('affordable')is False and 'width_evidence'in fr['WorkCheck']:
   # A recorded peek (not unobservable physical access): leak the minimum possible width into unknown quote.
   q['requested'][1]=fr['WorkCheck']['width_evidence']['possible_widths'].get('lower',fr['WorkCheck']['width_evidence']['possible_widths'].get('members',[1])[0]);done=True
  if r=='R06'and t=='case'and q.get('contribution_reads',[{}])[0].get('contribution')==1 and ops:
   d=json.loads(raw);pool=d.get('pool',{});ref=ops[0].get('reference')
   def w(z,seen=set()):
    if not isinstance(z,str)or z not in pool or z in seen:return 0
    v=pool[z]
    if type(v)is int:return max(1,v.bit_length())
    if v[0]=='natural':return v[1]
    return max((w(k,seen|{z})for k in(v[1]if v[0]=='tuple'else[v[4]])),default=1)
   if isinstance(ref,str)and isinstance(pool.get(ref),list)and pool[ref][0]in ('tuple','case')and w(ref)>1:q['contribution_reads'][0]['contribution']=w(ref);done=True
  if r=='R07'and t=='tuple'and len(s.get('slots',[]))!=len({json.dumps(z,sort_keys=True)for z in s.get('slots',[])}):
   seen=set();s['slots']=[z for z in s['slots']if not (json.dumps(z,sort_keys=True)in seen or seen.add(json.dumps(z,sort_keys=True)))];done=True
  if t=='tuple'and s.get('header')=={'kind':'tuple','arity':0}:
   if r=='R08'and empties and s.get('reference')not in empties:s['reference']=empties[0];done=True
   empties.append(s.get('reference'))
  if t=='compare':
   w=s.get('order_witness',{})
   if r=='R09'and w.get('method')=='digits'and type(w.get('first_difference'))is int and w['first_difference']>0:
    # A late-read occurrence is the first differing member; payload of additional read not asserted exact.
    z=copy.deepcopy(w['digit_reads'][-1]);z['index']=w['first_difference']-1;w['digit_reads'].append(z);done=True
   if r=='R10'and w.get('method')=='width'and w.get('digit_reads')==[]:
    w['digit_reads'].append(dict(position=1,index=0,digit=0,reference=ops[0]['reference'],sweep='compare'));done=True
  if t=='get':
   pos=fr.get('PositionCheck',{})
   if r=='R11'and pos.get('arity')==0 and not pos.get('in_range')and pos.get('accesses')==[]:
    pos['accesses'].append(dict(access='index-value',phase='PositionCheck',position=2,reference=pos['index'],value=0));done=True
   if r=='R12'and pos.get('in_range')and s.get('accesses')and s['accesses'][0].get('index')==0:
    s['route']='out-of-range';done=True
  pc=fr.get('PairCheck',{})
  if r=='R13'and pc.get('work_affordable')is False and pc.get('construction_affordable')is False and x.get('terminal',{}).get('stop',{}).get('axis')=='work':
   x['terminal']['stop']['axis']='construction';done=True
  if r=='R15'and t=='call':
   for z in q.get('prepayment',[]):
    if z.get('paid_event',{}).get('commit_ordinal')in calls:
     z['paid_event']['commit_ordinal']+=1;done=True;break
  if r=='R18'and fr.get('HostStop',{}).get('after')=='hold'and 'Release'in fr and 'Stage'not in fr and 'Commit'not in fr:
   x['fragments'].append(copy.deepcopy(fr['Release']));done=True
  if done:break
 else:
  done=False
  for x in rows:
   if r=='R14'and isinstance(x.get('selection'),dict)and x['selection'].get('kind')=='Q-CaseNone':x['selection']['kind']='else';done=True
   if r=='R16'and x.get('transition')=='rule-selection':
    for z in x.get('rejected',[]):
     if z.get('discarded_bindings')and z.get('failing_position',0)>1:z['discarded_bindings']=[];done=True;break
   if r=='R17'and x.get('transition')=='rule-selection'and x.get('selection')=='unmatched'and x.get('call_commit_ordinal'):
    x['kind']='pre-entry';done=True
   if done:break
  if r=='R19'and ev and obs=='linked-exact'and rows[-1].get('projection',{}).get('available')!=ev[-1]['settled']:
   rows[-1]['projection']['available']=ev[-1]['settled'];done=True
 if not done:return rc,b
 return rc,(''.join(jline(x)for x in rows)).encode()
def main():
 fixture=json.loads((P/'COVER.json').read_text());selected={(x['group'],x['id'])for x in fixture['selected']}
 model=module(compile(mutants.SRC,'model-mutant','exec'));summary={f'R{i:02}':dict(original=0,added=0)for i in range(1,21)};witness=[]
 unknown=0;unrealized=[]
 for g,n,b,_ in read_docs()+[(x["group"],x["id"],base64.b64decode(x["raw"]),None) for x in map(json.loads,(P/"TARGETED.jsonl").open())]:
  if g=='candidate'and(g,n)not in selected:continue
  for o in('ordinary','linked-exact'):
   r,_,rec=bounded(model,b,o)
   if type(r[0])!=int:unknown+=1;continue
   for x in sorted(hit(b,o,r[0],rec)):
    rr,z=change(x,b,o,r[0],rec)
    if (rr,z)==(r[0],rec):unrealized.append([x,g,n,o]);continue
    summary[x]['added'if g=='candidate'else'original']+=1
    witness.append(dict(fault=x,group=g,id=n,observer=o,before=r,after=[rr,hashlib.sha256(z).hexdigest()]))
 with (P/'READER-WITNESSES.jsonl').open('w')as f:
  for r in witness:f.write(jline(r))
 (P/'READER-SUMMARY.json').write_text(json.dumps(dict(unknown_cells=unknown,unrealized=unrealized,faults=summary),indent=2)+'\n')
 print(json.dumps(summary))
if __name__=='__main__':main()
