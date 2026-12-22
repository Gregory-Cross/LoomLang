"""Recursive model A. Normalized logical evidence, not evaluator byte schema."""
import json, sys
from collections import defaultdict
class End(Exception):
    def __init__(self,data):self.data=data
def run(d):
    defs=d['program']['definitions'];top=d['program']['entry']; pool={};names={}; rows=[]; visits=defaultdict(int); used=set(); prefix=0; formed=0; activation=1
    initial=[d['grant'].get('W',0),d['grant'].get('C',0)];bal=initial[:]
    def serial(v):
        if isinstance(v,int):return v
        if v[0]=='t':return ['tuple',[serial(x) for x in v[1]]]
        return ['case',v[1],v[2],serial(v[3])]
    def readpool(k):
        if k not in pool:
            p=d['pool'][k]
            if isinstance(p,int):v=p
            elif p[0]=='natural':v=sum(int(bit)<<i for i,bit in enumerate(p[2]))
            elif p[0]=='tuple':v=('t',tuple(readpool(x) for x in p[1]))
            else:v=('c',p[1],p[3],readpool(p[4]))
            pool[k]=v
        return pool[k]
    for k in d['pool']:
        v=readpool(k)
        if isinstance(v,int):names[v]=['canonical','natural-zero'] if v==0 else ['pool',k]
    def seed(k):
        p=d['pool'][k];v=pool[k]
        if not isinstance(v,int):
            if p[0]=='tuple':
                for x in p[1]:seed(x)
            else:seed(p[4])
            names[v]=['pool',k]
    empty=('t',());none=('c','option',0,empty)
    def pre():
        if any(k not in d['grant'] for k in ['W','C']):return 'missing-required-grant'
        if d['offered'][0] not in d['admissions']:return 'unadmitted-handle'
        choices={'option':2,'order':3,'truth':2}
        for n,c in d['declarations']:
            if n in choices:return 'built-in-choice-redeclared'
            choices[n]=c
        for data in defs.values():
            if 'rules' in data and not data['rules']:return 'empty-rule-definition'
            for r in data.get('rules',[]):
                if len(r['patterns'])!=len(data['parameters']):return 'rule-head-arity'
            for s in data['sites'].values():
                if s[0]=='case':
                    if s[1] not in choices:return 'undeclared-choice'
                    if s[2]>=choices[s[1]]:return 'case-number-out-of-range'
                if s[0]=='case_of':
                    b=[x[0] for x in s[3]]
                    if len(b)!=len(set(b)):return 'duplicate-branch-number'
                    if s[4] is None and len(set(b))<choices[s[2]]:return 'incomplete-case-coverage'
    refused=pre()
    if refused:return {'pre-entry':refused,'rows':[],'debit':[0,0]}
    for k in d['builtin_pool']+[d['admissions'][d['offered'][0]]]+[s[1] for data in defs.values() for s in data['sites'].values() if s[0]=='literal']:seed(k)
    names.setdefault(empty,['builtin','empty-tuple']);names.setdefault(none,['builtin','none'])
    def pair(r):return [names[r[0]],r[1],r[2]]
    def w(v):return max(1,v.bit_length()) if isinstance(v,int) else 1
    def event(fn,s,alpha,row,args,req,out=None,form=False,extra=None,variable=None):
        nonlocal prefix,formed
        visits[(fn,s)]+=1; v=visits[fn,s]; x,y=req; W,C=bal
        r={'type':'event','site':[fn,s,v,alpha],'row':row,'args':[pair(z) for z in args],'before':bal[:],'request':[x,y]}
        if extra is not None:r['detail']=extra
        if row=='call.ordinary':
            witness=[z[1] for z in args]
            assert len(witness)==len(set(witness)) and not used.intersection(witness) and all(0<i<=prefix for i in witness)
            used.update(witness)
        if W<x and variable:
            lo,hi=variable;r['request'][1]=lo if lo==hi else None
            D=[max(0,lo-C),max(0,hi-C)]
            r['width_interval']=[lo,hi];deficits=[x-W,D[0] if D[0]==D[1] else None];r['construction_deficit_interval']=D
        else:deficits=[max(0,x-W),max(0,y-C)]
        if W<x or C<y:
            axis='W' if W<x else 'C'; r.update(debit=[0,0],after=bal[:],deficits=deficits,stop=axis,held=[x,0] if variable and axis=='C' else [0,0]);rows.append(r)
            raise End({'kind':'cut','axis':axis,'site':r['site']})
        bal[0]-=x;bal[1]-=y;prefix+=1
        r.update(debit=[x,y],after=bal[:],prefix=prefix,deficits=[0,0])
        if out is not None:
            if form:
                hit=out in names
                if not hit:formed+=1;names[out]=['formed',formed]
                r['interned']=hit
            r['result']=names[out]
        rows.append(r)
        return (out,prefix,'paid')
    def match(p,v,path,trace):
        if p[0]=='var':return {p[1]:v}
        trace.append(['header',path])
        if isinstance(v,int) or v[0]!='c' or (v[1],v[2])!=(p[1],p[2]):return None
        trace.append(['payload',path])
        if not p[3]:return {} if v[3]==empty else None
        return match(p[3][0],v[3],path+[0],trace)
    def evaluate(fn,s,env,a,tail=False,depth=0):
        nonlocal activation
        node=defs[fn]['sites'][s];op=node[0]
        def ev(x,is_tail=False):return evaluate(fn,x,env,a,is_tail,depth)
        def E(row,args,req,out=None,form=False,extra=None,var=None):return event(fn,s,a,row,args,req,out,form,extra,var)
        if op=='literal':return E('literal.read',[],(1,0),pool[node[1]],extra=node[1])
        if op=='local':return E('local.read',[],(1,0),env[node[1]],extra=node[1])
        if op=='let':
            value=ev(node[1]);binder=fn+'.'+s
            rows.append({'type':'let','site':[fn,s,a],'binding':binder,'source':pair(value)})
            return evaluate(fn,node[2],{**env,binder:value[0]},a,tail,depth)
        if op=='case_of':
            visits[(fn,s)]+=1;visit=visits[fn,s]; loc=[fn,s,visit,a]
            rows.append({'type':'analysis-enter','site':loc})
            try:v=ev(node[1])
            except End as err:
                if err.data['kind']=='cut':rows.append({'type':'analysis-subject-cut','site':loc})
                raise
            x=v[0]
            if isinstance(x,int) or x[0]!='c' or x[1]!=node[2]:
                rows.append({'type':'analysis-select','site':loc,'subject':pair(v),'choice':'outside'})
                return (none,v[1],'structural-none')
            for i,(j,b) in enumerate(node[3]):
                if j==x[2]:
                    binder=f'{fn}.{s}.b{i}';rows.append({'type':'analysis-select','site':loc,'subject':pair(v),'choice':i,'binder':binder,'payload':names[x[3]]})
                    return evaluate(fn,b,{**env,binder:x[3]},a,tail,depth)
            rows.append({'type':'analysis-select','site':loc,'subject':pair(v),'choice':'else'})
            return ev(node[4],tail)
        if op=='call':
            args=[ev(x) for x in node[2]]; target=node[1]
            try:res=E('call.ordinary',args,(1,0),extra=target)
            except End:
                if 'rules'in defs[target]:rows.append({'type':'match','definition':target,'status':'unreached'})
                raise
            activation+=1; a2=activation
            rows.append({'type':'transfer','site':[fn,s,a],'target':target,'activation':a2,'depth':depth if tail and fn==target else depth+1,'replacement':tail and fn==target})
            data=defs[target];newdepth=depth if tail and fn==target else depth+1
            if 'root' in data:
                inner=evaluate(target,data['root'],{target+'.'+p:z[0] for p,z in zip(data['parameters'],args)},a2,True,newdepth)
            else:
                trace=[]; chosen=None
                for i,r in enumerate(data['rules']):
                    tentative={};tests=[];fail=None
                    for j,(p,z) in enumerate(zip(r['patterns'],args),1):
                        part=match(p,z[0],[j],tests)
                        if part is None:fail=j;break
                        tentative.update(part)
                    trace.append({'rule':i,'tests':tests,'failed_position':fail})
                    if fail is None:chosen=(i,r,tentative);break
                if chosen is None:
                    rows.append({'type':'match','definition':target,'activation':a2,'attempts':trace,'status':'unmatched'})
                    raise End({'kind':'failure','definition':target,'arguments':[serial(z[0]) for z in args],'held':[],'incoming':res[1]})
                i,r,t=chosen;bindings={f'{target}.r{i}.{k}':v for k,v in t.items()}
                rows.append({'type':'match','definition':target,'activation':a2,'attempts':trace,'status':'matched','rule':i,'bindings':{k:names[v] for k,v in bindings.items()}})
                inner=evaluate(target,r['body'],bindings,a2,True,newdepth)
            return (inner[0],res[1],'paid')
        if op=='tuple':
            args=[ev(s0) for s0 in node[1]];j=len(args)
            return E('tuple.form',args,(sum(w(z[0]) for z in args)+j+1,j+1),('t',tuple(z[0] for z in args)),True)
        if op=='case':
            z=ev(node[3]);return E('case.form',[z],(w(z[0])+2,2),('c',node[1],node[2],z[0]),True,extra=[node[1],node[2]])
        if op=='length':
            z=ev(node[1]);v=z[0]
            if isinstance(v,int) or v[0]!='t':return E('length.wrong-kind',[z],(w(v)+1,0),none)
            n=len(v[1]);return E('length.tuple',[z],(1+w(n),w(n)),n,True)
        if op=='get':
            z=ev(node[1]);i=ev(node[2]);v,k=z[0],i[0];row='get.wrong-kind';out=none
            if not isinstance(v,int) and v[0]=='t' and isinstance(k,int):
                if k<len(v[1]):row='get.inside';out=v[1][k]
                else:row='get.outside'
            return E(row,[z,i],(w(v)+w(k)+1,0),out)
        assert op=='prim'
        args=[ev(s0) for s0 in node[2]];x,y=[z[0] for z in args];p=node[1]
        a0,b0=w(x),w(y)
        if not isinstance(x,int) or not isinstance(y,int):return E(p+'.wrong-kind',args,(a0+b0+1,0),none)
        m=max(a0,b0);q=(2*(a0+b0+2)).bit_length()
        if p=='compare':
            return E('compare.same-width' if a0==b0 else 'compare.different-width',args,(a0+b0+4+4*q+(2*m if a0==b0 else 0),2),('c','order',0 if x<y else 2 if x>y else 1,empty),True)
        if p=='add':
            v=x+y;req=a0+b0+3*(m+1)+4*q;interval=(a0+1,a0+1) if a0==b0 and a0>=2 else (m,m+1)
        else:
            v=max(x-y,0);req=a0+b0+a0+4*q+2*(m+1)
            interval=(1,1) if a0<b0 else (1,max(1,a0-1)) if a0==b0 else (1,a0) if a0==b0+1 else (a0-1,a0)
        return E(p+'.natural',args,(req,w(v)),v,True,var=interval)
    try:
        v=pool[d['admissions'][d['offered'][0]]]
        event(top,'entry',None,'top.entry',[],(1,0),v)
        out=evaluate(top,defs[top]['root'],{top+'.'+defs[top]['parameters'][0]:v},1,True,0)
        final={'kind':'return','content':serial(out[0]),'reference':names[out[0]],'origin':out[1],'origin_kind':out[2]}
    except End as x:final=x.data
    return {'rows':rows,'terminal':final,'debit':[initial[i]-bal[i] for i in range(2)],'available':bal,'prefix':prefix}
if __name__=='__main__':
    for line in sys.stdin:
        print(json.dumps(run(json.loads(line)),separators=(',',':')))
