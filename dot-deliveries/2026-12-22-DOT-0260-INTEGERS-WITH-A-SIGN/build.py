import json, pathlib, hashlib
D=pathlib.Path(__file__).resolve().parent
P=D.parent
for r in json.loads((P/'public-inputs.json').read_text())['files']:
    assert hashlib.sha256((P/'inputs'/r['path']).read_bytes()).hexdigest()==r['sha256']
# Mathematical expression trees. Every occurrence receives a fresh addressed site.
def v(a):return ('v',a)
def lit(a):return ('lit',a)
def op(a,x,y):return ('prim',a,x,y)
def add(x,y):return op('add',x,y)
def sub(x,y):return op('sub',x,y)
def cmp(x,y):return op('compare',x,y)
def call(a,*xs):return ('call',a,xs)
def tup(*xs):return ('tuple',xs)
def tag(name,j,x):return ('case',name,j,x)
def z(j,x):return tag('zsign',j,x)
def order(j):return tag('order',j,lit('empty'))
def get(x,i):return ('get',x,lit(i))
def match(x,name,*arms):return ('case_of',x,name,arms)
def iff(x,y,lo,eq,hi):return match(cmp(x,y),'order',('a0',lo),('a1',eq),('a2',hi))
def le(n,init,body):return ('let',n,init,body)
def args(names):return tuple(v(x) for x in names.split())
def local(k):return v(k)
Z0=z(0,lit(0))
NONE=lit('none')
functions={}
def defn(name,params,expr):functions[name]=(params.split(),expr)
x,y=args('x y');s,m=args('s m');a,b=args('a b');sa,sb=args('sa sb');d,q,r=args('d q r')
defn('sgn','x',match(x,'zsign',('p',lit(0)),('n',lit(1))))
defn('mag','x',match(x,'zsign',('p',v('p')),('n',v('n'))))
# zero canonicalization only on constructed sign-tag values.
defn('pack','s m',iff(m,lit(0),NONE,z(0,m),iff(s,lit(0),NONE,z(0,m),z(1,m))))
defn('neg','x',match(x,'zsign',('p',call('pack',lit(1),v('p'))),
                     ('n',z(0,v('n')))))
defn('abs','x',match(x,'zsign',('p',z(0,v('p'))),('n',z(0,v('n')))))
defn('same_sign_sum','sa a b',call('pack',sa,add(a,b)))
diff=iff(a,b,call('pack',sb,sub(b,a)),Z0,call('pack',sa,sub(a,b)))
defn('sum_parts','sa a sb b',iff(sa,sb,diff,call('same_sign_sum',sa,a,b),diff))
defn('zadd','x y',call('sum_parts',call('sgn',x),call('mag',x),call('sgn',y),call('mag',y)))
defn('zsub','x y',call('zadd',x,call('neg',y)))
defn('sgnprod','a b',iff(a,b,lit(1),lit(0),lit(1)))
# Finite total natural source programs, not primitive mul/divmod rows.
# In ordinary natural loop b >=0; < branch unreachable.
acc=v('acc')
defn('natmul','a b acc',iff(b,lit(0),NONE,acc,call('natmul',a,sub(b,lit(1)),add(acc,a))))
defn('zmul','x y',call('pack',call('sgnprod',call('sgn',x),call('sgn',y)),
                    call('natmul',call('mag',x),call('mag',y),lit(0))))
defn('cmp_parts','sa a sb b',iff(sa,sb,order(2),
               iff(sa,lit(0),NONE,cmp(a,b),cmp(b,a)),order(0)))
defn('zcmp','x y',call('cmp_parts',call('sgn',x),call('mag',x),call('sgn',y),call('mag',y)))
# n,d are naturals; d>0 here. Tuple is (q,n_remaining).
n=v('n')
defn('natdiv','n d q',iff(n,d,tup(q,n),tup(add(q,lit(1)),lit(0)),
                              call('natdiv',sub(n,d),d,add(q,lit(1)))))
normal=tup(call('pack',v('sq'),q),z(0,r))
adjusted=tup(call('pack',v('sq'),add(q,lit(1))),z(0,sub(d,r)))
defn('fix_div','sa sq d q r',iff(sa,lit(0),NONE,normal,iff(r,lit(0),NONE,normal,adjusted)))
defn('zdiv_nz','x y d',
      le('qr',call('natdiv',call('mag',x),d,lit(0)),
         call('fix_div',call('sgn',x),call('sgnprod',call('sgn',x),call('sgn',y)),
              d,get(v('qr'),0),get(v('qr'),1))))
defn('zdiv','x y',le('d',call('mag',y),iff(d,lit(0),NONE,tup(Z0,x),call('zdiv_nz',x,y,d))))
# Unary dispatch: choice command/7. binary arms carry a tuple, unary signed value.
OPS=['zadd','zsub','zmul','zcmp','neg','abs','zdiv']
arms=[]
for j,fn in enumerate(OPS):
    p=v('command_payload_'+str(j))
    arms.append(('command_payload_'+str(j),call(fn,p) if fn in ('neg','abs') else call(fn,get(p,0),get(p,1))))
defn('main','input',match(v('input'),'zcmd',*arms))
# Lower to E3 program object, preserving ordering & separate lexical bindings.
out={}
for name,(params,body) in functions.items():
    sites={}
    def lower(e,env):
        i='s'+str(len(sites)); sites[i]=None
        k,*z=e
        if k=='v':r=['local',env[z[0]]]
        elif k=='lit':r=['literal','n'+str(z[0]) if isinstance(z[0],int) else z[0]]
        elif k=='prim':r=['prim',z[0],[lower(z[1],env),lower(z[2],env)]]
        elif k in ('call','tuple'):
            r=['call',z[0],[lower(t,env) for t in z[1]]] if k=='call' else ['tuple',[lower(t,env) for t in z[0]]]
        elif k=='case':r=['case',z[0],z[1],lower(z[2],env)]
        elif k=='get':r=['get',lower(z[0],env),lower(z[1],env)]
        elif k=='let':
            binder,init,body=z
            r=['let',lower(init,env),lower(body,{**env,binder:name+'.'+i})]
        elif k=='case_of':
            subj,which,arms=z
            r=['case_of',lower(subj,env),which,
                 [[j,lower(body,{**env,binder:name+'.'+i+'.b'+str(j)})]
                  for j,(binder,body) in enumerate(arms)],None]
        else:raise AssertionError(k)
        sites[i]=r;return i
    root=lower(body,{p:name+'.'+p for p in params})
    out[name]={'parameters':params,'sites':sites,'root':root}
# Program object is distinct from start envelope. All literals explicit under pool.
# User definitions zcmd/7 zsign/2 resolve in UTF-8 byte order.
bundle={'declarations':[['zsign',2],['zcmd',7]],
        'pool':{'n0':0,'n1':1,'empty':['tuple',[]],'none':['case','option',2,0,'empty']},
        'builtin_pool':['empty','none'],'program':{'entry':'main','definitions':out}}
(D/'PROGRAM.json').write_text(json.dumps(bundle,ensure_ascii=False,separators=(',',':'))+'\n')
print('public input hashes',10,'definitions',len(out),'sites',sum(len(d['sites']) for d in out.values()))
