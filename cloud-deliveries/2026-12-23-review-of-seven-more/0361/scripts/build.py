"""Small expression -> E3 site builder (reviewer's own)."""
import json
class Def:
    def __init__(s,name,params): s.name=name;s.params=params;s.sites={};s.n=0
    def new(s,node):
        k='u%d'%s.n;s.n+=1;s.sites[k]=node;return k
    def ex(s,e,env):
        t=e[0]
        if t=='v': return s.new(['local',env[e[1]]])
        if t=='lit': return s.new(['literal',e[1]])
        if t=='call': a=[s.ex(x,env) for x in e[2:]];return s.new(['call',e[1],a])
        if t=='tup': return s.new(['tuple',[s.ex(x,env) for x in e[1:]]])
        if t=='get': return s.new(['get',s.ex(e[1],env),s.ex(e[2],env)])
        if t=='con': return s.new(['case',e[1],e[2],s.ex(e[3],env)])
        if t=='let':
            k='u%d'%s.n;s.n+=1
            i=s.ex(e[2],env);b=s.ex(e[3],{**env,e[1]:s.name+'.'+k});s.sites[k]=['let',i,b];return k
        if t=='case':  # ('case',subj,choice,[(j,var,body)],else)
            k='u%d'%s.n;s.n+=1
            su=s.ex(e[1],env);br=[[j,s.ex(b,{**env,v:'%s.%s.b%d'%(s.name,k,i)})] for i,(j,v,b) in enumerate(e[3])]
            s.sites[k]=['case_of',su,e[2],br,None if e[4] is None else s.ex(e[4],env)];return k
        raise Exception(t)
def define(name,params,e):
    d=Def(name,params);r=d.ex(e,{p:name+'.'+p for p in params})
    return {'parameters':params,'root':r,'sites':d.sites}
class Pool:
    def __init__(s,base): s.p=dict(base);s.inv={json.dumps(v):k for k,v in s.p.items()}
    def put(s,v):
        k=json.dumps(v)
        if k not in s.inv:
            n='w%d'%len(s.p);s.p[n]=v;s.inv[k]=n
        return s.inv[k]
    def val(s,v):
        """int -> nat; ('t',..) tuple; (choice,j,payload,count) case"""
        if isinstance(v,int): return s.put(v)
        if v[0]=='t': return s.put(['tuple',[s.val(x) for x in v[1:]]])
        return s.put(['case',v[0],CNT[v[0]],v[1],s.val(v[2])])
CNT={'zrow':2,'qout':4,'option':2,'order':3,'truth':2}
def start(defs,decl,pool,inp,W=10**12,C=10**12,entry='main',name='x'):
    P=Pool(pool);i=P.val(inp)
    return {"batch":"R","start":name,"context":{"admission":"r","admission_map":"m","build":"b","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"p","schedule":"no-external-interruption","scope":"serial-root"},"pool":P.p,"admissions":{"input":i},"offered":["input"],"grant":{"W":W,"C":C},"declarations":decl,"program":{"entry":entry,"definitions":defs},"selection":[entry,"entry",1],"builtin_pool":[]}
