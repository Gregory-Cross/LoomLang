"""The Lean text of a program.json: names of binders become positions."""
import json,sys
t=json.load(open(sys.argv[1]));space=sys.argv[2]
pool=t['pool'];cnt=dict(t['declarations']);cnt.update(option=2,order=3,truth=2)
q=lambda s:json.dumps(s,ensure_ascii=False)
def val(k):
    v=pool[k]
    if type(v) is int:return '(.nat %d)'%v
    if v[0]=='tuple':return '(.tuple [%s])'%', '.join(map(val,v[1]))
    return '(.case ⟨%s, %d⟩ %d %s)'%(q(v[1]),v[2],v[3],val(v[4]))
D=t['program']['definitions'];names=list(D)
def body(f):
    d=D[f]
    def e(o,env):
        n=d['sites'][o];s='⟨%s, %s⟩'%(q(f),q(o));k=n[0];own=f+'.'+o
        L=lambda os:'[%s]'%', '.join(e(x,env) for x in os)
        if k=='local':return '(.loc %s %d)'%(s,env.index(n[1]))
        if k=='literal':return '(.lit %s %s)'%(s,val(n[1]))
        if k=='let':return '(.letIn %s %s %s)'%(s,e(n[1],env),e(n[2],[own]+env))
        if k=='call':return '(.call %s %d %s)'%(s,names.index(n[1]),L(n[2]))
        if k=='tuple':return '(.tup %s %s)'%(s,L(n[1]))
        if k=='case':return '(.cas %s ⟨%s, %d⟩ %d %s)'%(s,q(n[1]),cnt[n[1]],n[2],e(n[3],env))
        if k=='prim':return '(.prim %s .%s %s %s)'%(s,n[1],e(n[2][0],env),e(n[2][1],env))
        if k=='length':return '(.len %s %s)'%(s,e(n[1],env))
        if k=='get':return '(.get %s %s %s)'%(s,e(n[1],env),e(n[2],env))
        if k=='case_of':
            a=', '.join('(%d, %s)'%(j,e(b,['%s.b%d'%(own,i)]+env)) for i,(j,b) in enumerate(n[3]))
            return '(.caseOf %s %s ⟨%s, %d⟩ [%s] %s)'%(s,e(n[1],env),q(n[2]),cnt[n[2]],a,'none' if n[4] is None else '(some %s)'%e(n[4],env))
        raise ValueError(n)
    return e(d['root'],[f+'.'+p for p in d['parameters']])
print('import LoomE4.Program\n/-\nProgram 23 of the shelf, made from its file by a script. `checks/Audit.lean` compares the two whole.\n-/\nnamespace '+space+'\nset_option maxRecDepth 20000')
for f in names:print('def %sBody : Expr := %s\ndef %sDef : Def := ⟨%s, %d, .plain %sBody⟩'%(f,body(f),f,q(f),len(D[f]['parameters']),f))
print('def program : Program := ⟨[%s], [%s], %d⟩\nend %s'%(', '.join('⟨%s, %d⟩'%(q(a),b) for a,b in t['declarations']),', '.join(f+'Def' for f in names),names.index(t['program']['entry']),space))
