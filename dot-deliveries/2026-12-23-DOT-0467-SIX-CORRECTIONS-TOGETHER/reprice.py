"""Independent reader of the exact bound resolved 0444 starts; natural-only typed paths."""
import pathlib,json,copy,collections,hashlib,sys,resource
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));sys.setrecursionlimit(30000)
q=pathlib.Path(__file__).resolve().parents[1];src=next((q/'inputs/dot-deliveries').glob('*0444*'));out=q/'delivery'
H=lambda b:hashlib.sha256(b).hexdigest()
def bits(n):return max(1,n.bit_length())
def h(v):return bits(v) if isinstance(v,int) else 1
def enc(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()+b'\n'
class Model:
 def __init__(self,doc):
  self.d=doc;self.pool=doc['pool'];self.W=collections.Counter();self.C=collections.Counter();self.E=collections.Counter();self.v={}
 def pay(self,row,w,c):self.W[row]+=w;self.C[row]+=c;self.E[row]+=1
 def value(self,k):
  if k not in self.v:
   v=self.pool[k]
   self.v[k]=v if isinstance(v,int) else (tuple(self.value(x) for x in v[1]) if v[0]=='tuple' else ('case',v[1],v[3],self.value(v[4])))
  return self.v[k]
 def expr(self,n,k,env):
  d=self.d['program']['definitions'][n];a=d['sites'][k];op=a[0]
  E=lambda x:self.expr(n,x,env)
  if op=='local':self.pay('local.read',1,0);return env[a[1]]
  if op=='literal':self.pay('literal.read',1,0);return self.value(a[1])
  if op=='let':v=E(a[1]);return self.expr(n,a[2],dict(env,**{n+'.'+k:v}))
  if op=='tuple':
   vals=tuple(E(x) for x in a[1]);j=len(vals);self.pay('tuple.form',1+j+sum(map(h,vals)),j+1);return vals
  if op=='call':
   vals=[E(x) for x in a[2]];self.pay('call.ordinary',1,0);return self.call(a[1],vals)
  if op=='case_of':
   v=E(a[1]);assert v[:2]==('case',a[2]),(n,k,v)
   sel=next((j for j,(i,b) in enumerate(a[3]) if i==v[2]),None)
   if sel is None:return E(a[4])
   return self.expr(n,a[3][sel][1],dict(env,**{n+'.'+k+'.b'+str(sel):v[3]}))
  if op=='get':
   v,i=E(a[1]),E(a[2]);assert isinstance(v,tuple) and isinstance(i,int) and 0<=i<len(v)
   self.pay('get.inside',2+bits(i),0);return v[i]
  if op=='prim':
   x,y=[E(t) for t in a[2]];assert isinstance(x,int) and isinstance(y,int)
   a1,b=bits(x),bits(y);m=max(a1,b);p=bits(2*(a1+b+2));alpha=a1+b;kind=a[1]
   if kind=='compare':
    self.pay('compare.same-width' if a1==b else 'compare.different-width',alpha+4+4*p+(2*m if a1==b else 0),2)
    return ('case','order',0 if x<y else 1 if x==y else 2,())
   if kind=='add':z=x+y;self.pay('add.natural',alpha+3*(m+1)+4*p,bits(z));return z
   if kind=='sub':z=max(0,x-y);self.pay('sub.natural',alpha+a1+4*p+2*(m+1),bits(z));return z
   if kind=='mul':z=x*y;self.pay('mul.natural',alpha+(a1+b)+8*p+2*(a1*b+a1+b),bits(z));return z
   if kind=='shr':
    far=a1<2**(b-1);R=1 if far else max(1,a1-(0 if b==1 else 2**(b-1)));z=x>>y
    self.pay('shr.natural',alpha+R+4*bits(2*(a1+2))+(1 if far else b+R),bits(z));return z
   if kind=='divmod':
    if y==0:self.pay('divmod.zero',alpha+4,3);return(0,x)
    v,r=divmod(x,y)
    if a1<b:
     R=a1+4;T=8*p;g=2*(a1+4);row='divmod.short'
    else:
     B=b+1;K=a1-b+1;R=3+max(1,K)+min(a1,b);T=B+8*p;g=2*B+2*K*(3*B+1)+2*b+3;row='divmod.funded'
    self.pay(row,alpha+R+T+g,3+bits(v)+bits(r));return (v,r)
   raise AssertionError(kind)
  raise AssertionError(op)
 def call(self,n,vs):
  d=self.d['program']['definitions'][n];assert len(vs)==len(d['parameters'])
  return self.expr(n,d['root'],{n+'.'+p:v for p,v in zip(d['parameters'],vs)})
 def run(self):
  self.pay('top.entry',1,0)
  vs=[self.value(self.d['admissions'][a]) for a in self.d['offered']]
  r=self.call(self.d['program']['entry'],vs);return dict(result=json.loads(json.dumps(r)),W=sum(self.W.values()),C=sum(self.C.values()),E=sum(self.E.values()),rowW=dict(self.W),rowC=dict(self.C),rows=dict(self.E))
def guard(doc):
 d=copy.deepcopy(doc)
 if d['start'].startswith('library'):return d
 entry=d['program']['definitions'][d['program']['entry']];s=entry['sites'];root=entry['root'];assert s[root][0]=='let';letD=s[root][2];assert s[letD][0]=='let';body=s[letD][2]
 assert 'guardRoot'not in s
 v0=next(k for k,v in d['pool'].items() if v==0);v2=next(k for k,v in d['pool'].items() if v==2)
 s[letD][2]='guardRoot';s['guardRoot']=['case_of','guardCmp','order',[[0,body]],'guardReject']
 s['guardCmp']=['prim','compare',['guardZero','guardScale']];s['guardZero']=['literal',v0];s['guardScale']=['local',d['program']['entry']+'.'+root]
 s['guardReject']=['tuple',['guardTwo']+['guardZ'+str(i) for i in range(4)]];s['guardTwo']=['literal',v2]
 for i in range(4):s['guardZ'+str(i)]=['literal',v0]
 return d
def replace_scale_zero(doc):
 # Rebuild only offered tuple by referencing existing immutable pool roots for zero and 1.
 d=copy.deepcopy(doc);v0=next(k for k,v in d['pool'].items() if v==0);v1=next(k for k,v in d['pool'].items() if v==1)
 k=d['admissions'][d['offered'][0]];p=d['pool'][k];assert p[0]=='tuple'
 # Preserve key and choose canonical existing values. Model not admission checker.
 p[1][0]=v0
 if d['start'].startswith('check_'):p[1][2:]=[v0,v1]
 return d
def main():
 old=[json.loads(x) for x in (src/'RESULTS.jsonl').read_text().splitlines()]
 rows=[];checks=[];zs=[]
 for r in old:
  name=r['kind']+str(r['digits']);raw=(src/'starts'/f'{name}.json').read_bytes();assert H(raw)==r['start_sha256']
  doc=json.loads(raw);m=Model(doc).run();c=Model(guard(doc)).run()
  match={k:(m[k]==r[k]) for k in ('result','W','C','rowW','rowC','rows')};match['events']=m['E']==r['events']
  # exact funded new start grant and byte hash, no generator replay.
  change=guard(doc);change['grant']={'W':c['W'],'C':c['C']}
  b=enc(change);(q/'corrected-starts').mkdir(exist_ok=True);(q/'corrected-starts'/f'{name}.json').write_bytes(b)
  checks.append(dict(name=name,old=r['start_sha256'],new=H(b),before=match,old_model=m,oldExpected=dict(W=r['W'],C=r['C'],E=r['events']),new_model=c))
  rows.append(dict(name=name,old=[m['W'],m['C'],m['E']],new=[c['W'],c['C'],c['E']],delta=[c['W']-m['W'],c['C']-m['C'],c['E']-m['E']],same_result=m['result']==c['result'],all_old_match=all(match.values()),inputOld=r['start_sha256'],inputNew=H(b)))
  if r['digits']==25:
   zero=replace_scale_zero(doc);before=Model(zero).run();after=Model(guard(zero)).run();zs.append(dict(name=name,old=before,new=after))
 (out/'REPRICE-ROWS.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'REPRICE-DETAIL.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in checks));(out/'SCALE-ZERO.json').write_text(json.dumps(zs,indent=2)+'\n')
 for r in rows:print(r['name'],r['all_old_match'],r['old'],r['new'],r['delta'],r['same_result'])
if __name__=='__main__':main()
