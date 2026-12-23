from panel import *
from collections import Counter
def topup():
 prior=list(map(json.loads,(D/'bank.jsonl').read_text().splitlines()))
 rng=random.Random(33220261224)
 results=[];stats=[]
 for kind,ops in [('integer',IOPS),('fraction',FOPS)]:
  slots=[(op,j) for op in ops for j in range(arity(kind,op))]
  for co in ('wrong','right'):
   done={encode(x['cmd']) for x in prior if x['kind']==kind and x['cohort']==co}
   initial=len(done);i=0;dup=0;added=0
   while len(done)<1000:
    assert i<100000
    if co=='wrong':
     op,pos=slots[i%len(slots)];xs=right_args(kind,op,rng,i)
     xs[pos]=bad_arg(kind,op,pos,i+10000)
    else:op=ops[i%len(ops)];pos=None;xs=right_args(kind,op,rng,i)
    cmd=command(kind,op,payload(kind,op,xs));packed=pack(cmd);identity=encode(packed);i+=1
    if identity in done:dup+=1;continue
    done.add(identity);added+=1
    results.append(dict(kind=kind,cohort=co+'-distinct-topup',op=op,position=pos,key=f'{kind}-{co}-extra{added:03}',cmd=packed,expected=pack(oracle(kind,cmd))))
   stats.append(dict(kind=kind,cohort=co,initial_distinct=initial,added=added,final_distinct=len(done),candidates=i,rejected_duplicates=dup))
 (D/'topup-bank.jsonl').write_bytes(b''.join(encode(r) for r in results))
 (D/'topup-stats.json').write_text(json.dumps(stats,indent=2)+'\n')
 docs={k:graph(k,'F') for k in ('integer','fraction')};pred=[]
 for r in results:
  cmd=unpack(r['cmd']);out,m=model(docs[r['kind']],cmd);assert pack(out)==r['expected']
  raw=encode(make_start(docs[r['kind']],cmd,m.W,m.C,r['key'],r['kind']))
  pred.append(dict(r,W=m.W,C=m.C,E=m.E,shown=display(out) if type(out)!=int else out,bytes=len(raw),sha256=sha(raw)))
 (D/'topup-predictions.jsonl').write_bytes(b''.join(encode(r) for r in pred))
 print('topup',len(results),stats)
def common_panel():
 graphs={k:graph('fraction',k) for k in 'OMF'}
 rows=[]
 for h in (8,16,32,64,128):
  scale=1<<(h-1)
  for n,d in [(3,5),(13,21),(55,89)]:
   target=Fraction(n,d);u,v=bezout(n,d);claim=(frac(target),z(u),z(v))
   for op,p in [('add',(frac(1,d*scale),frac(target-Fraction(1,d*scale)))),('mul',(frac(scale,31),frac(31*n,d*scale)))]:
    prices={}
    for name,g in graphs.items():
     ca,m=model(g,command('fraction',op,p));ch,c=model(g,command('fraction','check'+op,p+claim));assert ca==ok(frac(target)) and ch==1
     prices[name]=[[m.W,m.C,m.E],[c.W,c.C,c.E]]
    rows.append(dict(h=h,target=[n,d],op=op,payload=pack(p),claim=[pack(x) for x in claim],prices=prices))
 (D/'common-factor-extra.json').write_text(json.dumps(rows,indent=2)+'\n')
 print('common extra',len(rows),Counter((r['op'],k,tuple(r['prices'][k][1][i]<r['prices'][k][0][i] for i in range(2))) for r in rows for k in 'OMF'))
if __name__=='__main__':topup();common_panel()
