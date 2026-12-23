"""Frozen panel generator. Creates exact E3 normal starts with a unique content pool."""
import pathlib,json,sys
SIZES={'chain':(64,128,256,512),'wide':(256,512,1024,2048),
       'live':(16,32,64,128),'equal':(16,32,64,128),'deep':(4,8,16,32)}
def enc(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def base(f,n,defs,pool,root='v',declarations=(),profile='a3b-pair'):
    name=f'{f}-{n}'
    return dict(batch='DOT0309',start=name,context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile=profile),export='b',program=name,schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h':root},offered=['h'],grant={'W':10000000,'C':1000000},declarations=list(declarations),program={'entry':'d','definitions':defs},selection=['d','entry',1],builtin_pool=[])
def tree(s,root,par='p'):return {'parameters':[par],'sites':s,'root':root}
def doc(f,n):
    if f=='chain':
        pool={'zero':0,'v':['tuple',[]],'z':['case','chain',2,0,'v']}
        last='z'
        for i in range(n):
            label=f'q{i}';pool[label]=['case','chain',2,1,last];last=label
        # A case arm binds its payload in d.n1.b1; at the root this self call is a jump.
        sites={'n0':['local','d.p'],'n1':['case_of','n0','chain',[[0,'n2'],[1,'n3']],None],
               'n2':['literal','zero'],'n3':['call','d',['n4']],'n4':['local','d.n1.b1']}
        return base(f,n,{'d':tree(sites,'n1')},pool,last,[['chain',2]])
    if f=='wide':
        a=(1<<n)-1;b=(1<<(n-1))+1
        sites={'n0':['local','d.p'],'n1':['literal','b'],'n2':['prim','add',['n0','n1']]}
        return base(f,n,{'d':tree(sites,'n2')},{'v':a,'b':b})
    if f in ('live','equal'):
        pool={'v':0}
        if f=='live':
            for i in range(1,n):pool[f'x{i}']=i
        sites={}
        inners=[]
        for i in range(n):
            a=f'a{i}';b=f'b{i}';sites[a]=['literal',f'x{i}' if f=='live' and i else 'v'];sites[b]=['tuple',[a]];inners.append(b)
        sites['outer']=['tuple',inners];sites['back']=['literal','v'];sites['root']=['let','outer','back']
        return base(f,n,{'d':tree(sites,'root')},pool)
    assert f=='deep'
    defs={}
    for i in range(n):
        name='d' if i==0 else f'd{i}'
        if i==n-1:defs[name]=tree({'n0':['local',name+'.p']},'n0')
        else:
            defs[name]=tree({'n0':['local',name+'.p'],'n1':['call',f'd{i+1}',['n0']],
                             'n2':['literal','zero'],'n3':['prim','add',['n1','n2']]},'n3')
    return base(f,n,defs,{'v':1,'zero':0})
if __name__=='__main__':
    p=pathlib.Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
    for f,sizes in SIZES.items():
        for n in sizes:(p/f'{f}-{n}.json').write_bytes(enc(doc(f,n)))
    print('20 documents')
