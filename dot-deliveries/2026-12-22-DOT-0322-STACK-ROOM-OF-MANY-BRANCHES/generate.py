"""Frozen independent E3 choice panel, exact documents and layout predictions."""
import json,pathlib,sys,hashlib,math
P=pathlib.Path
FLAT=(2,10,50,52,53,64,100,250,1000)
BRANCH_DEPTH=(1,2,4,8,16,32,50,52,53,64,96,128,152,156,157,158,160,200)
SUBJECT_DEPTH=(1,2,4,8,16,32,50,52,53,64,76,78,79,80,81,96,128)
UNEQUAL=(2,8,32,64,128,140,150,156,157,158,160,200,256)
HELD=(1,4,8,16,32,40,64,100,128,150,156,157,158,160,200,256)
CALLS=(2,10,20,25,26,27,28,29,32,50,100,250,1000)
CHAIN=(1,2,8,32,62,63,64,65)
def definition(root,sites,params=('p',)):return dict(parameters=list(params),root=root,sites=sites)
def base(name,defs,k,j,pool=None):
    pool={'payload':7,**(pool or {}),'v':['case','c',k,j,'payload']}
    run=f'{name}-take{j}'
    return dict(batch='DOT0322',start=run,context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program=name,schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h':'v'},offered=['h'],grant={'W':10000000,'C':1000000},declarations=[['c',k]],program=dict(entry='d',definitions=defs),selection=['d','a',1],builtin_pool=[])
def flat(k,j,calls=False):
    name=('calls' if calls else 'flat')+f'-{k}'
    sites={'s':['local','d.p'],'a':['case_of','s','c',[[i,f'b{i}'] for i in range(k)],None]}
    pool={}
    for i in range(k):
        sites[f'x{i}']=['local',f'd.a.b{i}'];sites[f'y{i}']=['literal',f'n{i}'];pool[f'n{i}']=1000+i
        sites[f'b{i}']=['call','h',[f'x{i}',f'y{i}']] if calls else ['prim','add',[f'x{i}',f'y{i}']]
    defs={'d':definition('a',sites)}
    if calls:defs['h']=definition('r',{'r':['prim','add',['x','y']],'x':['local','h.x'],'y':['local','h.y']},('x','y'))
    return base(name,defs,k,j,pool)
def nested(d,j,subject=False):
    name=('subject' if subject else 'nested')+f'-{d}'
    ss={}
    # Root name a at level 0, inner levels a1, a2...
    a=lambda i:'a' if i==0 else f'a{i}'
    for i in range(d):
        if subject:
            sub=a(i+1) if i<d-1 else f's{i}'
            if i==d-1:ss[sub]=['local','d.p']
            ss[f'b{i}']=['local','d.p'];ss[f'c{i}']=['local','d.p']
            ss[a(i)]=['case_of',sub,'c',[[0,f'b{i}'],[1,f'c{i}']],None]
        else:
            sub=f's{i}';ss[sub]=['local','d.p']
            first=a(i+1) if i<d-1 else f'b{i}'
            if i==d-1:ss[first]=['local',f'd.{a(i)}.b0']
            ss[f'c{i}']=['local',f'd.{a(i)}.b1']
            ss[a(i)]=['case_of',sub,'c',[[0,first],[1,f'c{i}']],None]
    return base(name,{'d':definition('a',ss)},2,j)
def tuples(m,j,unequal=False):
    name=('unequal' if unequal else 'held')+f'-{m}'
    k=8 if unequal else 4
    ss={'s':['local','d.p'],'a':['case_of','s','c',[[i,f'b{i}'] for i in range(k)],None]}
    pool={}
    for i in range(k):
        width=m if not unequal or i==k//2 else 1
        children=[]
        for r in range(width):
            x=f'x{i}_{r}';key=f'n{i}_{r}';children.append(x)
            ss[x]=['literal',key];pool[key]=1000+i*10000+r
        ss[f'b{i}']=['tuple',children]
    return base(name,{'d':definition('a',ss)},k,j,pool)
def chain(d,j):
    name=f'chain-{d}'
    ss={'s':['local','d.p'],'a':['case_of','s','c',[[0,'b'],[1,'e']],None],
        'b':['call','h0',['x']],'x':['local','d.a.b0'],'e':['local','d.a.b1']}
    defs={'d':definition('a',ss)}
    for i in range(d):
        n=f'h{i}'
        if i==d-1: defs[n]=definition('r',{'r':['local',n+'.p']})
        else: defs[n]=definition('r',{'r':['call',f'h{i+1}',['x']],'x':['local',n+'.p']})
    return base(name,defs,2,j)
def children(item):
    if item[0]=='case_of':return [item[1],*[x[1] for x in item[3]],*([item[4]] if item[4] else [])]
    if item[0] in ('prim','call'): return item[2]
    if item[0]=='tuple':return item[1]
    if item[0]=='let':return item[1:]
    assert item[0] in ('local','literal'),item
    return []
def layout(defn,new):
    sites=defn['sites']
    def walk(n,carried=False):
        x=sites[n];cs=children(x)
        subs=[walk(c,x[0] in ('case_of','let') and i>0) for i,c in enumerate(cs)]
        if x[0]=='case_of':
            if new:
                b,h=subs[0]; paths=subs[1:]
                b+=max([0,*[v[0]+int(i<len(x[3])) for i,v in enumerate(paths)]])
                h=max([h,*[v[1] for v in paths]])
            else:b=sum(v[0] for v in subs)+len(x[3]);h=sum(v[1] for v in subs)
        else:b=sum(v[0] for v in subs)+int(x[0]=='let');h=sum(v[1] for v in subs)
        return b,h+int(not carried)
    b,h=walk(defn['root'])
    return len(defn['parameters'])+b+h,b,h
def estimate(defn,model,new,root):
    cells,b,h=model
    sites=defn['sites'];calls=[len(x[2]) for x in sites.values() if x[0]=='call']
    choice=any(x[0]=='case_of' for x in sites.values())
    # Explicit heuristic: author-reported 272 for 5 cells and 72,224 for
    # 3003 cells suggests 152 overhead for root with choice on earlier GCC.
    # Source says old -O0 compound clears can cost 32 bytes each, new spare.
    overhead=152 if root else 160
    passbytes=0
    if calls:
        passbytes=24*(max(calls)+int(new and choice))+(0 if new and choice else 32*sum(calls))
    return (24*cells+overhead+passbytes+15)//16*16
def enc(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def main(out):
    out=P(out);out.mkdir(exist_ok=True);panel=[]
    families=[('flat',FLAT,lambda n,j:flat(n,j),lambda n:n),
              ('nested',BRANCH_DEPTH,lambda n,j:nested(n,j),lambda n:2),
              ('subject',SUBJECT_DEPTH,lambda n,j:nested(n,j,True),lambda n:2),
              ('unequal',UNEQUAL,lambda n,j:tuples(n,j,True),lambda n:8),
              ('held',HELD,lambda n,j:tuples(n,j),lambda n:4),
              ('calls',CALLS,lambda n,j:flat(n,j,True),lambda n:n),
              ('chain',CHAIN,chain,lambda n:2)]
    for fam,sizes,make,kfun in families:
        for n in sizes:
            k=kfun(n);docs=[];first=None
            for j in sorted({0,k//2,k-1}):
                d=make(n,j);b=enc(d);fn=d['start']+'.json';(out/fn).write_bytes(b);docs.append(dict(path=fn,sha256=hashlib.sha256(b).hexdigest(),branch=j));first=first or d
            defs=first['program']['definitions']
            row=dict(family=fam,size=n,design=first['context']['program'],docs=docs,models={})
            for new,label in ((False,'old'),(True,'new')):
                model={}
                for i,(name,de) in enumerate(defs.items()):
                    c=layout(de,new)
                    model[name]=dict(cells=c[0],binders=c[1],temps=c[2],approx_frame=estimate(de,c,new,i==0))
                row['models'][label]=model
            panel.append(row)
    (out/'PREDICTIONS.json').write_text(json.dumps(panel,indent=2)+'\n')
    print(len(panel),'designs',sum(len(r['docs']) for r in panel),'documents')
if __name__=='__main__':main(sys.argv[1])
