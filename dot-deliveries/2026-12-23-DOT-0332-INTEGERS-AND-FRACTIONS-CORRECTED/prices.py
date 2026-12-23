"""Reprice sealed historical banks and controlled product/certificate cases."""
from library import *
from panel import oracle,frac,bezout
import integer_prices as zc
from collections import Counter,defaultdict
import sys,statistics
sys.setrecursionlimit(18000)
D=Path(__file__).resolve().parent
ROOT=D.parent/'inputs/dot-deliveries'
IP=ROOT/'2026-12-22-DOT-0303-INTEGERS-AS-TWO-ROWS'
FP=ROOT/'2026-12-22-DOT-0310-FRACTIONS-IN-EDITION-3'
oldmul=zc.nmul
R,plus,KB=zc.R,zc.plus,zc.K
def newmul(a,b):
 if a==0 or b==0:return oldmul(a,b)
 return plus(R(4),KB(a,0),KB(b,0),R(2),KB(a,b),R(8),zc.ladder(min(a,b),1,max(a,b)))
def H(n):return (0,0) if n==1 else plus(R(5),(1+bt(n),bt(n)),KB(n,n),KB(1,1))
def Jnat(a):return plus(R(7),KB(a,0),KB(1,1))
def Jint(a):return plus(R(9),KB(a if a>=0 else -a-1,0),KB(1,1))
def iprice(op,args,variant):
 zc.nmul=oldmul if variant=='O' else newmul
 try:raw=zc.price(op,args)
 finally:zc.nmul=oldmul
 if variant in ('O','U'):return raw
 guards=[Jnat(args[0])] if op=='fromnat' else [Jint(a) for a in args]
 n=arity('integer',op)
 extra=R(5) if variant=='F' and op=='check' else R(n) if variant=='E' and n>1 else R(0)
 return plus(raw,H(n),*guards,extra)
def mprice(doc,cmd):
 v,m=model(doc,cmd);return v,[m.W,m.C,m.E]
def i_payload(op,args):return args[0] if op=='fromnat' else z(args[0]) if op in ('neg','size') else tuple(map(z,args))
def signed_summary(x,y):
 return ['less' if a<b else 'equal' if a==b else 'more' for a,b in zip(x[:2],y[:2])]
def main():
 I={k:graph('integer',k) for k in 'OUEF'};F={k:graph('fraction',k) for k in 'OMF'}
 out=[];summary=defaultdict(lambda:Counter())
 for path in sorted(IP.glob('PREDICTIONS-*.jsonl')):
  for row in map(json.loads,path.read_text().splitlines()):
   op,args=row['op'],row['args'];cmd=command('integer',op,i_payload(op,args));want=oracle('integer',cmd);prices={}
   for k,g in I.items():
    v,p=mprice(g,cmd);assert v==want,(row['key'],k)
    assert tuple(p[:2])==iprice(op,args,k),(row['key'],k,p,iprice(op,args,k))
    prices[k]=p
   assert prices['O']==[row['W'],row['C'],row['E']]
   out.append(dict(kind='integer',key=row['key'],cohort=row['cohort'],op=op,args=args,prices=prices))
   for k,p in prices.items():
    summary['integer',row['cohort'],op,k].update({'W':p[0],'C':p[1],'E':p[2],'N':1})
 for path in sorted(FP.glob('PREDICTIONS-*.jsonl')):
  for row in map(json.loads,path.read_text().splitlines()):
   op=row['op'];cmd=command('fraction',op,unpack(row['payload']));want=oracle('fraction',cmd);prices={}
   assert pack(want)==row['expected']
   for k,g in F.items():
    v,p=mprice(g,cmd);assert v==want,(row['key'],k,pack(v),pack(want));prices[k]=p
   assert prices['O']==[row['W'],row['C'],row['E']],(row['key'],prices['O'],row['W'],row['C'],row['E'])
   # Exact arity guard adds only H(n) on every prior proper envelope (all sealed cases).
   assert tuple(prices['F'][:2])==plus(prices['M'][:2],H(arity('fraction',op)))
   out.append(dict(kind='fraction',key=row['key'],cohort=row['cohort'],op=op,payload=row['payload'],prices=prices))
   for k,p in prices.items():summary['fraction',row['cohort'],op,k].update({'W':p[0],'C':p[1],'E':p[2],'N':1})
 (D/'historical-repriced.jsonl').write_bytes(b''.join(encode(r) for r in out))
 (D/'price-sums.json').write_text(json.dumps([dict(kind=k[0],cohort=k[1],op=k[2],variant=k[3],**v) for k,v in summary.items()],indent=2)+'\n')
 # Same data, 0260 old aggregate vs new; old per-start costs not present, cannot recompute pair-direction counts.
 oldhist=json.loads((IP/'PRICE-COMPARISON.json').read_bytes())
 old_sums=[]
 for op,v in oldhist['old_new_small'].items():
  q=[r for r in out if r['kind']=='integer' and r['cohort']=='small' and r['op']==op]
  assert len(q)==v['count'],(op,len(q),v['count'])
  old_sums.append(dict(op=op,N=len(q),historical_0260_sum=v['old_sum'],historical_0303_sum=v['new_sum'],F_sum=[sum(r['prices']['F'][i] for r in q) for i in range(2)]))
 # integer division checker paired old/new
 checkrows=[];cnt=defaultdict(Counter)
 for r in oldhist['checker_rows']:
  a,b,q,x=r['args'];co=r['cohort'];d=iprice('div',[a,b],'F');v=iprice('check',[a,b,q,x],'F')
  rel=signed_summary(v,d);cnt[co].update({'W_'+rel[0]:1,'C_'+rel[1]:1,'both':int(rel==['less','less'])})
  checkrows.append(dict(**r,div_F=d,check_F=v))
 # all 98 unchanged fraction certificate claims reprice both alternatives M and F, fair same guard.
 ff=json.loads((FP/'PRICE-COMPARISON.json').read_bytes());pairs=[];fcnt=defaultdict(Counter)
 for r in ff['checker_pairs']:
  op=r['operation'];p=unpack(r['inputs']);claim=tuple(unpack(c) for c in r['claim']);prices={}
  for k,g in F.items():
   _,calc=mprice(g,command('fraction',op,p));v,chk=mprice(g,command('fraction','check'+op,p+claim));assert v==1;prices[k]=[calc,chk]
   rel=signed_summary(chk,calc);fcnt[op,k].update({'W_'+rel[0]:1,'C_'+rel[1]:1,'both':int(rel==['less','less'])})
  assert prices['O']==[r['computer'],r['checker']]
  pairs.append(dict(operation=op,inputs=r['inputs'],claim=r['claim'],prices=prices))
 # common-factor families (sum1/d+(d-1)/d; product d*(1/d))
 common=[]
 for h in [2,4,8,16,32,64,128]:
  d=1<<(h-1)
  for op,p in [('add',(frac(1,d),frac(d-1,d))),('mul',(frac(d),frac(1,d)))]:
   claim=(frac(1),z(0),z(1));prices={}
   for k,g in F.items():
    a,x=mprice(g,command('fraction',op,p));v,y=mprice(g,command('fraction','check'+op,p+claim));assert a==Case('qout',0,frac(1)) and v==1
    prices[k]=[x,y]
   common.append(dict(h=h,op=op,prices=prices))
 # width/pattern comparison at both orders. Body recurrence exact on both source choices.
 products=[]
 for h in list(range(2,17))+[32,64,128]:
  y=1<<(h-1)
  for family,a,b in [('3-power',3,y),('power-3',y,3),('3-ones',3,2*y-1),('ones-3',2*y-1,3),
                       ('same-width',y,2*y-1),('reverse-same-width',2*y-1,y),('equal',y,y)]:
   o=oldmul(a,b);q=newmul(a,b)
   products.append(dict(h=h,family=family,a=a,b=b,old=o,new=q,delta=[q[i]-o[i] for i in range(2)]))
 # guard placement fair comparison incl invalid controls (F/E have same expected result).
 bank=[json.loads(x) for x in (D/'bank.jsonl').read_text().splitlines()]
 guards=[]
 for r in bank:
  if r['kind']!='integer' or r['cohort'] not in ('wrong','envelope','right'):continue
  cmd=unpack(r['cmd']);want=unpack(r['expected']);prices={}
  for k in ('E','F'):
   v,p=mprice(I[k],cmd);assert v==want;prices[k]=p
  if r['cohort']=='right':
   v,p=mprice(I['U'],cmd);assert v==want;prices['U']=p
  guards.append(dict(key=r['key'],cohort=r['cohort'],op=r['op'],prices=prices))
 ret=dict(historical_0260_aggregate=old_sums,integer_checker_rows=checkrows,integer_checker_counts={k:dict(v) for k,v in cnt.items()},fraction_checker_pairs=pairs,
          fraction_checker_counts=[dict(op=k[0],variant=k[1],**v) for k,v in fcnt.items()],common_factor=common,products=products,guard_placement=guards)
 (D/'price-studies.json').write_text(json.dumps(ret,indent=2)+'\n')
 print('history repriced',len(out), 'integer division check',dict(cnt), 'fraction',dict(fcnt))
 print('guard E/F/U total over 1000 proper starts', {k:[sum(r['prices'][k][i] for r in guards if 'U' in r['prices']) for i in range(3)] for k in 'EFU'})
 print('common-factor new F',[(x['h'],x['op'],x['prices']['F'][:2]) for x in common])
if __name__=='__main__':main()
