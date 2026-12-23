"""The 40 starts of 0365, built from the seven public deliveries. SRC365 holds one folder per branch."""
import json,glob,gzip,base64,csv,copy,io
from ev import Case,NONE
def load(X):
    at=lambda n:glob.glob(f'{X}/{n}-*/dot-deliveries/*')[0]
    J=lambda n,f:json.load(open(at(n)+'/'+f))
    JL=lambda n,f:[json.loads(l)for l in open(at(n)+'/'+f)if l.strip()]
    tu=lambda v:tuple(map(tu,v))if isinstance(v,list)else v
    z=lambda n:Case('zrow',int(n<0),n if n>=0 else -n-1)
    zs=lambda v:tuple(map(z,v));zm=lambda m:tuple(map(zs,m))
    def ll(xs):
        r=()
        for x in reversed(list(xs)):r=(x,r)
        return r
    def poolof(a):
        P=a['pool'];o={}
        def val(k):
            if k not in o:
                v=P[k];o[k]=v if type(v)is int else tuple(map(val,v[1]))if v[0]=='tuple'else Case(v[1],v[3],val(v[4]))
            return o[k]
        for k in P:val(k)
        return o
    from ev import std_pool as _s
    def std_pool():  # 0359 names its two pair lists
        return {**_s(),'pairs5':tuple((i,j)for i in range(5)for j in range(i+1,5)),'pairs33':tuple((i,j)for i in range(3)for j in range(3,6))}
    out=[]
    def add(n,key,f,x):
        a=J(n,f);out.append((n,key,f,a.get('program',a),{**std_pool(),**(poolof(a)if'pool'in a else{})},x,dict(map(tuple,a.get('declarations',[['planar',3]]if n=='0359'else[])))))
    GR=J('0346','GROUPS.json');dat={r['id']:r for r in JL('0346','DATA.jsonl')}
    for k in('C1-iso-0','C2-iso-1','C4-iso-0','C4-iso-1','C4--V4-1'):
        r=dat[k];add('0346',k,'PROGRAM.json',(tu(GR[r['A']]),tu(GR[r['B']]),r['mode'],Case('claim',r['claim'][0],tu(r['claim'][1]))))
    for r in J('0348','PANEL.json')['primary'][:6]:add('0348',r['name'],'PROGRAM.json',tu(r['root']))
    pp={r['key']:r for r in J('0353','PANEL.json')}
    for d in(2,3,5,13,61,199):add('0353',f'positive-{d}','PROGRAM.json',tu(pp[f'positive-{d}']['input']))
    M={r['id']:r['certificate']for r in J('0354','MATRICES.json')}
    for k in('P00','P01','P03','P05','P07'):
        c=M[k];add('0354',k,'PROGRAM-snf.json',(c['m'],c['n'],*[zm(c[q])for q in('A','D','U','Ui','V','Vi','B')],zs(c['q'])))
    c=J('0354','OBSTRUCTION.json')[0]['certificate'];add('0354','OB','PROGRAM-ob.json',(c['m'],c['n'],zm(c['A']),zs(c['b']),zs(c['y']),z(c['g']),zs(c['q']),z(c['t']),z(c['r'])))
    ar=next(a for a in J('0359','ARCHIVES.json')['archives']if a['path']=='PANEL.json')
    pl={r['key'].lower():r for r in json.loads(gzip.decompress(b''.join(base64.b64decode(open(at('0359')+'/'+q['path']).read())for q in ar['chunks'])))}
    def cs(v):return tuple(map(cs,v))if isinstance(v,list)else Case(v['case'][0],v['case'][1],cs(v['case'][2]))if isinstance(v,dict)else v
    for k in('tetrahedron','cube','octahedron','petersen','k5','k33'):add('0359',k,'PROGRAM.json',cs(pl[k]['input']))
    F={r['id']:r['cert']for r in J('0360','POLYNOMIALS.json')}
    for k in('P00','P01','P02','P03','P04','P05','P06'):
        c=F[k];q={'factor':lambda:Case('claim',0,(ll(zs(c['a'])),ll(zs(c['b'])))),'eisenstein':lambda:Case('claim',1,(c['p'],c['shift']))}.get(c['kind'],lambda:Case('claim',2,ll((r['p'],ll(map(ll,r['factors'])))for r in c['rows'])))()
        add('0360',k,'PROGRAM.json',(ll(zs(c['f'])),q))
    for k in('harmonic','continued','two-equations','mixed'):
        a=J('0361',k+'-START.json');add('0361',k,k+'-START.json',poolof(a)[a['admissions'][a['offered'][0]]])
    return out,at
