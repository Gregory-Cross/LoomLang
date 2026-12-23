"""Iterative version of the exact E3 tariff evaluator; avoids host call stack limits.
Shared data classes/row price helpers with model.py; checks full outputs/charges against it first.
"""
from model import Machine,PriceLimit,Case,NONE,nat,bits,h
class IterMachine(Machine):
    def run(self):
        self.pay(1);tasks=[];vs=[]
        def enqueue_call(name,args):
            d=self.defs[name];assert len(args)==len(d['parameters'])
            env={name+'.'+p:v for p,v in zip(d['parameters'],args)}
            tasks.append(('eval',name,d['root'],env))
        def pop_args(n):
            if n==0:return []
            v=vs[-n:];del vs[-n:];return v
        enqueue_call(self.entry,[self.input])
        try:
            while tasks:
                kind,*x=tasks.pop()
                if kind=='eval':
                    d,s,env=x;row=self.defs[d]['sites'][s];op,*a=row
                    def ev(site):tasks.append(('eval',d,site,env))
                    if op=='literal':self.pay(1);vs.append(self.pool[a[0]])
                    elif op=='local':self.pay(1);vs.append(env[a[0]])
                    elif op=='let':tasks.append(('bind',d,s,a[1],env));ev(a[0])
                    elif op=='call':
                        tasks.append(('call',a[0],len(a[1])))
                        for z in reversed(a[1]):ev(z)
                    elif op=='tuple':
                        tasks.append(('tuple',len(a[0])))
                        for z in reversed(a[0]):ev(z)
                    elif op=='length':tasks.append(('length',));ev(a[0])
                    elif op=='get':tasks.append(('get',));ev(a[1]);ev(a[0])
                    elif op=='prim':
                        tasks.append(('prim',a[0]));ev(a[1][1]);ev(a[1][0])
                    elif op=='case':tasks.append(('case',a[0],a[1]));ev(a[2])
                    elif op=='case_of':tasks.append(('analysis',d,s,a[1],a[2],a[3],env));ev(a[0])
                    else:raise ValueError(op)
                elif kind=='bind':
                    d,s,body,env=x;val=vs.pop();e=env.copy();e[d+'.'+s]=val;tasks.append(('eval',d,body,e))
                elif kind=='call':name,n=x;args=pop_args(n);self.pay(1);enqueue_call(name,args)
                elif kind=='tuple':
                    n=x[0];args=tuple(pop_args(n));self.pay(sum(map(h,args))+n+1,n+1);vs.append(args)
                elif kind=='length':
                    a=vs.pop()
                    if isinstance(a,tuple):n=len(a);self.pay(1+bits(n),bits(n));vs.append(n)
                    else:self.pay(h(a)+1);vs.append(NONE)
                elif kind=='get':
                    a,b=pop_args(2)
                    if isinstance(a,tuple) and nat(b) and b<len(a):self.pay(2+bits(b));vs.append(a[b])
                    else:self.pay(h(a)+h(b)+1);vs.append(NONE)
                elif kind=='prim':
                    op=x[0];a,b=pop_args(2)
                    if not(nat(a) and nat(b)):self.pay(h(a)+h(b)+1);vs.append(NONE);continue
                    u,v=bits(a),bits(b);m=max(u,v);p=bits(2*(u+v+2))
                    if op=='add':z=a+b;self.pay(u+v+m+1+4*p+2*(m+1),bits(z));vs.append(z)
                    elif op=='sub':z=max(0,a-b);self.pay(u+v+u+4*p+2*(m+1),bits(z));vs.append(z)
                    elif op=='compare':self.pay(u+v+3+4*p+1+(2*m if u==v else 0),2);vs.append(Case('order',0 if a<b else 1 if a==b else 2,()))
                    else:raise ValueError(op)
                elif kind=='case':q=vs.pop();self.pay(h(q)+2,2);vs.append(Case(x[0],x[1],q))
                elif kind=='analysis':
                    d,s,name,branches,default,env=x;val=vs.pop()
                    if isinstance(val,Case) and val.name==name:
                        for pos,(tag,body) in enumerate(branches):
                            if tag==val.tag:
                                e=env.copy();e[f'{d}.{s}.b{pos}']=val.payload;tasks.append(('eval',d,body,e));break
                        else:
                            if default is None:vs.append(NONE)
                            else:tasks.append(('eval',d,default,env))
                    else:vs.append(NONE)
                else:raise ValueError(kind)
            assert len(vs)==1,len(vs);return vs[0],'return'
        except PriceLimit:return None,'over-work-limit'
def measure_iter(d,limit=None):
    m=IterMachine(d,limit);v,end=m.run();return v,dict(outcome=end,W=m.W,C=m.C,events=m.events)
