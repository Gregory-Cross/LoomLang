"""names2.py TEXT...: what an edit does to the names of parts it doesn't touch. gone: the old name names nothing any more;
taken: the old name is still there and names ANOTHER part (nobody notices). Path = the rule under review; kind = kind and count."""
import collections
from h import *
def look(p,on):
    p.lines,p.sites={}, {}; p.build(); path={id(n):k for k,n in p.sites.items()}; kind={}
    if on:
        for f,d in p.defs.items():
            c=collections.Counter()
            def go(n):
                b=n.label or (n.name if n.op=='let' else None)
                if not b:
                    b={'prim':lambda:n.name,'word':lambda:'read-'+n.name,'const':lambda:'lit','value':lambda:'lit','call':lambda:'call-'+n.name}.get(n.op,lambda:n.op)()
                    c[b]+=1; b+=str(c[b]) if c[b]>1 else ''
                kind[id(n)]=(f,b)
                for m in n.parts: go(m)
            for b in ([d['root']] if d['rules'] is None else [r[1] for r in d['rules']]): go(b)
    return path,kind
def slots(p):
    for f,d in p.defs.items():
        if d['rules'] is None: yield 'block',d,'root',d['root']
        else:
            for i,r in enumerate(d['rules']): yield 'rule',d['rules'],i,r[1]
        st=[d['root']] if d['rules'] is None else [r[1] for r in d['rules']]
        while st:
            n=st.pop()
            for i,m in enumerate(n.parts): st.append(m); yield ('block' if n.op=='let' and i==1 or n.op=='look' and i>0 else 'part'),n.parts,i,m
N=lambda op,parts=(),**k: L.Node(op,0,parts,**k)
num=lambda v: N('value',value=v)
def setr(c,i,n,kind):
    if kind=='rule': c[i]=(c[i][0],n,*c[i][2:])
    else: c[i]=n
T=collections.OrderedDict()
def note(what,b,a,skip=()):
    r=T.setdefault(what,[0]*7); r[0]+=1
    for j in (0,1):
        inv={v:k for k,v in a[j].items()}
        for k,old in b[j].items():
            if k in skip or k not in a[j]: continue
            if j==0: r[1]+=1
            if a[j][k]!=old: r[(2 if j==0 else 4)+(old in inv)]+=1
def try_(what,p,b,do,undo,skip=()):
    do()
    try: a=look(p,1)
    except L.Refused: undo(); return
    undo(); note(what,b,a,skip)
for file in sys.argv[1:]:
    p=L.Program(open(file).read()); p.orders={}; b=look(p,1); S=list(slots(p)); S=S[::max(1,len(S)//40)]
    for kind,c,i,n in S:
        ed=[]
        if kind!='part':
            ed+=[('a let line',N('let',[num(0),n],name='zz',quoted=False)),('a guard',N('look',[num(0),num(0),n],choice='truth',arms=[(0,None)],other=True,style='guard',steps=['then','else'],rest=1))]
        if not L.ends_in_choice(n): ed+=[('E becomes E + 0',N('prim',[n,num(0)],name='add')),('E becomes 0 + E',N('prim',[num(0),n],name='add'))]
        for w,x in ed: try_(w,p,b,lambda:setr(c,i,x,kind),lambda:setr(c,i,n,kind))
        if n.op=='tuple': try_('a first field in a tuple',p,b,lambda:n.parts.insert(0,num(0)),lambda:n.parts.pop(0))
        if n.op=='let':
            o=n.name
            if not n.quoted:
                # rename the let and its reads
                reads=[];st=[n.parts[1]]
                while st:
                    m=st.pop(); st+=m.parts
                    if m.op=='word' and m.name==o: reads.append(m)
                def ren(x):
                    n.name=x
                    for m in reads: m.name=x
                try_('a let gets another name',p,b,lambda:ren('zz'),lambda:ren(o),{id(n)})
    for f,d in p.defs.items():
        if d['rules']: 
            r0=d['rules'][0]; new=([['con','option',0,[]]]+[['var',f'q{j}'] for j in range(1,len(d['params']))],num(0),[f'q{j}' for j in range(1,len(d['params']))],1)
            try_('a first rule',p,b,lambda:d['rules'].insert(0,new),lambda:d['rules'].pop(0))
print('| Edit | tried | parts looked at | path: gone | path: taken by another | kind: gone | kind: taken by another |\n|---|---:|---:|---:|---:|---:|---:|')
for k,r in T.items(): print(f'| {k} | {r[0]} | {r[1]} | '+' | '.join(f'{x} ({100*x/max(1,r[1]):.1f} %)' for x in r[2:6])+' |')
