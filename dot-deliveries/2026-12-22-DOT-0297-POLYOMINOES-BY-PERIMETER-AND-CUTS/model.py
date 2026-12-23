"""Author logical E3 model; parse written site trees, not the Python macro syntax.
No evaluator/compiled run, no physical cost, no private record serialization."""
from collections import Counter
from pathlib import Path
import json
class Jump:
    def __init__(self,f,args,e):self.f=f;self.args=args;self.e=e
def bits(v):return max(1,v.bit_length())
def h(v):return bits(v) if type(v) is int else 1
class Machine:
    def __init__(self,doc):
        self.doc=doc; self.ds=doc['program']['definitions']
        self.pool={}; self.rows=Counter();self.w=self.c=self.events=self.peak=0
        self.used=bytearray([0])
        for k,v in doc['pool'].items():
            self.pool[k]=v if type(v) is int else () if v==['tuple',[]] else ('option',0,())
        self.validate()
    def validate(self):
        for d,df in self.ds.items():
            seen=set()
            def walk(o,scope):
                assert o not in seen;seen.add(o);op,*a=df['sites'][o]
                if op=='local':assert a[0] in scope
                elif op=='literal':assert a[0] in self.pool
                elif op=='let':
                    walk(a[0],scope);walk(a[1],scope|{d+'.'+o})
                elif op=='call':
                    assert a[0] in self.ds and len(a[1])==len(self.ds[a[0]]['parameters'])>0
                    for v in a[1]:walk(v,scope)
                elif op=='case_of':
                    assert a[1]=='order' and a[3] is not None
                    walk(a[0],scope)
                    for k,(_,v) in enumerate(a[2]):walk(v,scope|{d+'.'+o+'.b'+str(k)})
                    walk(a[3],scope)
                elif op=='prim':
                    assert a[0] in ('add','sub','compare') and len(a[1])==2
                    for v in a[1]:walk(v,scope)
                elif op=='tuple':
                    for v in a[0]:walk(v,scope)
                elif op in ('get','length'):
                    for v in a:walk(v,scope)
                else:raise AssertionError(op)
            walk(df['root'],{d+'.'+p for p in df['parameters']})
            assert seen==set(df['sites'])
    def pay(self,row,w,c):
        assert w>=1 and c>=0
        self.events+=1; assert self.events<=10000000,'MODEL CAPPED paid events'
        self.w+=w;self.c+=c;self.rows[row]+=1
        self.used.append(0)
        return self.events
    def invoke(self,f,args,depth):
        self.peak=max(self.peak,depth);assert depth<=64,'MODEL CAPPED open calls'
        first=None
        while True:
            d=self.ds[f];assert len(args)==len(d['parameters'])
            env={f+'.'+p:v for p,v in zip(d['parameters'],args)}
            ans=self.eval(f,d['root'],env,depth,True)
            if not isinstance(ans,Jump):return ans[0],first if first is not None else ans[1]
            if first is None:first=ans.e
            f,args=ans.f,ans.args
    def eval(self,f,o,env,depth,tail=False):
        op,*a=self.ds[f]['sites'][o]
        ex=lambda x:self.eval(f,x,env,depth)
        if op=='local':return env[a[0]],self.pay('local.read',1,0)
        if op=='literal':return self.pool[a[0]],self.pay('literal.read',1,0)
        if op=='let':
            v,_=ex(a[0]);e=dict(env,**{f+'.'+o:v})
            return self.eval(f,a[1],e,depth,tail)
        if op=='case_of':
            v,_=ex(a[0]);assert v[0]==a[1]
            for i,(tag,body) in enumerate(a[2]):
                if tag==v[1]:return self.eval(f,body,dict(env,**{f+'.'+o+'.b'+str(i):v[2]}),depth,tail)
            return self.eval(f,a[3],env,depth,tail)
        if op=='call':
            vs=[ex(x) for x in a[1]];orig=[e for _,e in vs]
            assert len(set(orig))==len(orig) and not any(self.used[e] for e in orig)
            for e in orig:self.used[e]=1
            cid=self.pay('call.ordinary',1,0)
            args=[v for v,_ in vs]
            if tail and a[0]==f:return Jump(a[0],args,cid)
            v,_=self.invoke(a[0],args,depth+1)
            return v,cid
        if op=='tuple':
            v=tuple(ex(x)[0] for x in a[0])
            return v,self.pay('tuple.form',sum(map(h,v))+len(v)+1,len(v)+1)
        if op=='get':
            t,_=ex(a[0]);i,_=ex(a[1]);assert type(t) is tuple and type(i) is int and 0<=i<len(t)
            return t[i],self.pay('get.inside',2+bits(i),0)
        if op=='length':
            t,_=ex(a[0]);assert type(t) is tuple
            j=len(t);return j,self.pay('length.tuple',1+bits(j),bits(j))
        if op=='prim':
            x,_=ex(a[1][0]);y,_=ex(a[1][1]);assert type(x) is int and type(y) is int
            b1,b2=bits(x),bits(y);m=max(b1,b2);p=bits(2*(b1+b2+2))
            if a[0]=='add':v=x+y;return v,self.pay('add.natural',b1+b2+3*(m+1)+4*p,bits(v))
            if a[0]=='sub':v=max(x-y,0);return v,self.pay('sub.natural',b1+b2+b1+4*p+2*(m+1),bits(v))
            assert a[0]=='compare'
            tag=0 if x<y else 1 if x==y else 2
            return ('order',tag,()),self.pay('compare.'+('same-width' if b1==b2 else 'different-width'),b1+b2+4+4*p+(2*m if b1==b2 else 0),2)
        raise AssertionError(op)
    def run(self):
        n=self.pool[self.doc['admissions'][self.doc['offered'][0]]]
        self.pay('top.entry',1,0)
        v,_=self.invoke(self.doc['program']['entry'],[n],1)
        rows=[]
        while v:
            row,v=v; rows.append(list(row))
        return sorted(rows)
def main():
    tables=json.loads(Path('TABLES.json').read_bytes());result={}
    for n in range(1,7):
        doc=json.loads(Path('start-'+str(n)+'.json').read_bytes());m=Machine(doc)
        rows=m.run();assert rows==tables[str(n)],(n,rows,tables[str(n)])
        r={'W':m.w,'C':m.c,'paid_events':m.events,'peak_activations':m.peak,'row_paid_counts':dict(sorted(m.rows.items())),'histogram':rows}
        result[n]=r;print(n,json.dumps(r),flush=True)
    Path('PRICES.json').write_text(json.dumps(result,indent=1)+'\n')
if __name__=='__main__':main()
