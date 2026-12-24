import pathlib,json,importlib.util,sys,hashlib,copy
from model import Model,Unsupported,bits
root=pathlib.Path(sys.argv[1]);base=root/'examples';spec=importlib.util.spec_from_file_location('bound_shelf',base/'run.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
E=1000000

def doc_for(graph,data,kind='value',grant=100000000):
    d,_,_=m.make_start(graph,kind,{'data':data,'grant':{'W':min(grant,m.MAX_GRANT),'C':min(grant,m.MAX_GRANT)}})
    d['context']['descriptors']['profile']='a4-pair';return d

def proof(n):
    if n==2:return {'leaf':True}
    if n==3:return {'g':2,'factors':[{'q':2,'k':1,'t':1,'proof':proof(2)}]}
    if n==7:return {'g':3,'factors':[{'q':2,'k':1,'t':3,'proof':proof(2)},{'q':3,'k':1,'t':2,'proof':proof(3)}]}
    raise ValueError(n)

def shelf(i,n):
    folder=next(base.glob(f'{i:02d}-*')); graph=json.loads((folder/'program.json').read_text())
    if i in (1,2,3):data=n
    elif i==4:data=[3]*n
    elif i==5:data={'case':'option','number':1,'payload':n}
    elif i==6:data=[2*n,n]
    elif i==7:data=[n+3,3]
    else:data={'question':{'n':n,'claim':'prime'},'evidence':{'proof':proof(n)}}
    return doc_for(graph,data,'prime' if i==8 else 'value',E*(n+1))

def tri(k):return k*(k+1)//2

def forecast(i,n):
    if i==1:return 'exact',1+bits(n+2),bits(n+2)
    if i==2:return 'exact',3,2
    if i==3:return 'exact',max([3+3*n+sum(bits(i) for i in range(n))+2]+[3+3*(n-k)+sum(bits(i) for i in range(k,n))+(bits(tri(k-1)) if k>1 else 0)+bits(tri(k)) for k in range(1,n+1)]),2*(n+1)+sum(bits(i) for i in range(n))+sum(bits(tri(k)) for k in range(1,n+1))
    if i==4:return 'exact',max([3+4*n+sum(bits(i) for i in range(1,n+1))+bits(n)+2]+[3+4*i+sum(bits(j) for j in range(1,i+1))+(bits(3*(n-i-1)) if i<n-1 else 0)+bits(3*(n-i)) for i in range(n)]),(n+1)*(bits(n)+2)+sum(bits(i) for i in range(1,n+1))+sum(bits(3*j) for j in range(1,n+1))
    if i==5:return 'exact',3,0
    if i==6:return 'exact',3+bits(2*n),2+bits(2*n)
    if i==7:return 'exact',7+bits(n),2+bits(n)
    G=E*(n+1);return 'upper',G+(G+1)*201,None

def match_doc(arm,n):
    p=next((root/'dot-deliveries').glob('*0605*/measurement'));graph=json.loads((p/(arm+'.json')).read_text());rows=[list(range(n)) for _ in range(n)]; M=list(range(n));A=list(range(n));B=[]
    if arm=='packed': data=[n,n,[(1<<n)-1]*n,M,(1<<n)-1,0]
    elif arm=='plain':data=[n,n,rows,M,M,[1]*n,[0]*n]
    else:data=[n,n,[[i,j] for i in range(n) for j in range(n)],[[i,i] for i in range(n)],A,B]
    return doc_for(graph,data)

def ramsey(n):
    p=next((root/'dot-deliveries').glob('*0612*/program'));g=json.loads((p/'program.json').read_text());rows=json.loads((p/'GRAPHS.json').read_text())[0]['input'][3]; return doc_for(g,[n,3,3,[r&((1<<n)-1) for r in rows[:n]]])

# Benign hand-written small graphs for equivalent-result examples; all operations are ordinary arithmetic.
def toy(k,n):
    sites={};defs={};pool={'x':n,'one':1,'zero':0}
    # avoid duplicate pool labels in native preparation later; logical model ignores equality of starting contents
    def node(a):i='s'+str(len(sites));sites[i]=a;return i
    def loc(name):return node(['local','main.'+name])
    def lit(name):return node(['literal',name])
    def tup(vs):return node(['tuple',vs])
    def add(a,b):return node(['prim','add',[a,b]])
    def bind(init,body):
        i=node(None);sites[i]=['let',init,body(i)];return i
    if k=='dead': rt=bind(tup([loc('p')]),lambda _ :loc('p'))
    elif k=='dead-control':rt=loc('p')
    elif k=='bind-control':rt=bind(add(loc('p'),lit('one')),lambda i:tup([loc(i),loc('p')]))
    elif k=='bind-inline':rt=tup([add(loc('p'),lit('one')),loc('p')])
    elif k=='scope-short':rt=tup([bind(tup([loc('p')]),lambda _:loc('p')),tup([loc('p')])])
    elif k=='scope-long':rt=bind(tup([loc('p')]),lambda _:tup([loc('p'),tup([loc('p')])]))
    elif k=='order-left':rt=add(node(['length',tup([loc('p') for _ in range(8)])]),add(loc('p'),lit('one')))
    elif k=='order-right':rt=add(add(loc('p'),lit('one')),node(['length',tup([loc('p') for _ in range(8)])]))
    else:
        # Each countdown's result is zero, one tail-recursive and one ordinary non-tail.
        compare=node(['prim','compare',[loc('p'),lit('zero')]])
        done=lit('zero'); dec=node(['prim','sub',[loc('p'),lit('one')]])
        call=node(['call','main',[dec]])
        again=call if k=='tail' else add(call,lit('zero'))
        rt=node(['case_of',compare,'order',[[1,done]],again])
    return {'program':{'entry':'main','definitions':{'main':{'parameters':['p'],'root':rt,'sites':sites}}},'pool':pool,'admissions':{'h':'x'},'offered':['h']}

def emit(case,n,d,f,c):
    result={'case':case,'n':n,'forecast_kind':f[0],'forecast_peak':f[1],'forecast_C':c,'start_sha256':hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    try:result.update(Model(d).run()); result['status']='MODELED'
    except (Unsupported,KeyError,TypeError,ValueError,IndexError,RecursionError) as e:result['status']='NOT MODELED: '+type(e).__name__;result['detail']=str(e) if isinstance(e,Unsupported) else 'unsupported source shape or model cap'
    print(json.dumps(result,sort_keys=True),flush=True)

def main():
    for i in range(1,9):
        ns={1:[3,7,31],2:[2,6,31],3:[0,3,8],4:[0,3,8],5:[1,7,31],6:[1,3,15],7:[1,3,15],8:[2,3,7]}[i]
        for n in ns:
            f,k,c=forecast(i,n);emit(f'shelf{i:02d}',n,shelf(i,n),(f,k),c)
    for arm in ('packed','plain','old0591'):
        for n in (2,3,4):
            u=5*150*(2*n+10) if arm!='old0591' else (11+5*(n*n+n))*120*(2*n+10)
            emit(arm,n,match_doc(arm,n),('upper',u),None)
    for n in (3,4,5):emit('ramsey',n,ramsey(n),('upper',(n+8)*120*(n+8)),None)
    for k in ('dead','dead-control','bind-control','bind-inline','scope-short','scope-long','order-left','order-right','tail','nontail'):
        for n in ([0,3,8] if k in ('tail','nontail') else [1,3,15]):
            h=bits(n+1);dd=bits(n+9);f={'dead':3,'dead-control':1,'bind-control':1+h+3,'bind-inline':1+h+3,'scope-short':6,'scope-long':8,'order-left':max(14,1+4+h+dd),'order-right':max(14+h,1+4+h+dd)}.get(k)
            emit(k,n,toy(k,n),('exact' if f is not None else 'shape-only',f),None)
if __name__=='__main__':main()
