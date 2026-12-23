import json,copy
def rewrite(template):
    t=copy.deepcopy(template)
    for name,d in t['program']['definitions'].items():
        original=d['sites']; out={}; counter=0
        def fresh():
            nonlocal counter
            while True:
                k='anf'+str(counter); counter+=1
                if k not in original and k not in d['parameters']:return k
        def visit(k):
            assert k not in out, ('shared source site',name,k)
            v=original[k].copy(); typ=v[0]
            if typ in ('literal','local'):out[k]=v;return k
            if typ=='let':
                v[1]=visit(v[1]);v[2]=visit(v[2]);out[k]=v;return k
            if typ=='case_of':
                v[1]=visit(v[1]);v[3]=[[j,visit(s)]for j,s in v[3]]
                if v[4] is not None:v[4]=visit(v[4])
                out[k]=v;return k
            if typ in ('call','prim'):children=v[2]
            elif typ=='tuple':children=v[1]
            elif typ=='get':children=v[1:]
            elif typ=='case':children=[v[3]]
            elif typ=='length':children=[v[1]]
            else:raise ValueError(v)
            # Freeze rule: lift all children if any is complex, preserving order.
            lifted=any(original[s][0] not in ('literal','local') for s in children)
            children=[visit(c) for c in children]
            binds=[]
            if lifted:
                reads=[]
                for s in children:
                    b,l=fresh(),fresh();out[l]=['local',name+'.'+b];binds.append((b,s));reads.append(l)
                children=reads
            if typ in ('call','prim'):v[2]=children
            elif typ=='tuple':v[1]=children
            elif typ=='get':v[1:]=children
            elif typ=='case':v[3]=children[0]
            elif typ=='length':v[1]=children[0]
            out[k]=v; root=k
            for b,s in reversed(binds):
                out[b]=['let',s,root];root=b
            return root
        if 'root' in d:d['root']=visit(d['root'])
        else:
            for r in d['rules']:r['body']=visit(r['body'])
        d['sites']=out
    return t

def sites(t):return sum(len(d['sites']) for d in t['program']['definitions'].values())
