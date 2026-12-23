import glob,json,importlib.util,copy,pathlib,math,random
BASE=pathlib.Path(__file__).resolve().parent.parent
SHELF=next((BASE/'inputs/dot-deliveries').glob('*0408*'))/'examples'
spec=importlib.util.spec_from_file_location('shelf',SHELF/'run.py');shelf=importlib.util.module_from_spec(spec);spec.loader.exec_module(shelf)
names=['prime','shortest','pell','planarity','polynomial','code']; sizes=[[2,3,5,7,11],list(range(2,7)),list(range(1,6)),list(range(3,8)),list(range(2,7)),list(range(3,8))]
def template(i):return json.loads(next(SHELF.glob(f'{i+8:02d}*/program.json')).read_text())
def original(i,j):return json.loads(next(SHELF.glob(f'{i+8:02d}*/input-{j}.json')).read_text())
def factor(n):
    d=2;out=[]
    while d*d<=n:
        k=0
        while n%d==0:n//=d;k+=1
        if k:out.append((d,k))
        d+=1
    if n>1:out.append((n,1))
    return out
def proof(n):
    if n==2:return {'leaf':True}
    fs=factor(n-1)
    g=next(g for g in range(2,n) if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q,k in fs))
    return {'g':g,'factors':[dict(q=q,k=k,t=(n-1)//q,proof=proof(q))for q,k in fs]}
def make(i,n,wrong=False,variant=0):
    if i==0:
        q=dict(n=n,claim='prime');e=dict(proof=proof(n))
        if wrong:
            if n==2:e['proof']=proof(3)
            else:e['proof']['g']=1
    elif i==1:
        q=dict(n=n,s=1,t=n,edges=[[j,j+1,1]for j in range(1,n)],claim='distance',distance=n-1);e=dict(S=[1]*n,T=[1]*n,P=list(range(n)),path=list(range(1,n)))
        if wrong:
            if variant%2:e['P'][-1]+=1
            else:e['path']=e['path'][:-1]
    elif i==2:
        a=n; q=dict(d=a*a+1,claim='plus',x=2*a*a+1,y=2*a);e=dict(a0=a,period=[[a,1,2*a]])
        if wrong:q['x']+=1
    elif i==3:
        q=dict(n=n,edges=[[j,(j+1)%n]for j in range(n)],claim='planar')
        faces=[list(range(0,2*n,2)),[1]+list(range(2*n-1,2,-2))]
        rotations=[[2*j,(2*j-1)%(2*n)] if j else [0,2*n-1] for j in range(n)]
        # Match shelf orientation rotations at j>0 [incoming reverse,outgoing].
        rotations=[[0,2*n-1]]+[[2*j-1,2*j]for j in range(1,n)]
        darts=[]
        for d in range(2*n):
            u=d//2 if d%2==0 else ((d//2)+1)%n;f=d%2
            darts.append([u,rotations[u].index(d),f,faces[f].index(d),d^1])
        forest=[[0,0,n]]+[[0,j,j-1]for j in range(1,n)]
        e=dict(rotations=rotations,darts=darts,faces=faces,forest=forest)
        if wrong:e['faces'][0][-1]^=1
    elif i==4:
        q=dict(coefficients=[2]+[0]*(n-1)+[1],claim='eisenstein');e=dict(prime=2,shift=0)
        if wrong:q['coefficients'][0]=4
    else:
        q=dict(n=n,G=[[1]*n],d=n,claim='plain');e=dict(witness=[[1],[1]*n],lower=[[0]*n,[1]*n])
        if wrong:q['d']=n+1
    return dict(data=dict(question=q,evidence=e),grant={'W':10000000,'C':10000000})
def expected(i,x,wrong):
    _,claim=shelf.adapt(names[i],x['data'])
    return claim if not wrong else 'truth.0(⟨⟩)'
def encode(t,i,x):return shelf.make_start(t,names[i],x)
