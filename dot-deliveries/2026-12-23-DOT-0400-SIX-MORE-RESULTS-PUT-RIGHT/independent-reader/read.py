import importlib.util
import json
import pathlib
import sys

names=['','entry','definitions','sites','a b','"\\','[x](:),','日本語😀','%656e747279','line\nbreak e\u0301']

def graph(i):
    a,b,c,d,e,f,g,h,j,k=names[i:]+names[:i]
    return {'entry':a,'definitions':{
        a:{'parameters':[d],'sites':{
            k:['case_of',f,b,[[2,h],[0,g]],None],
            g:['call',b,[c]],
            e:['local',e],
            h:['case',j,2,e],
            c:['literal',c],
            f:['prim','compare',[e,e]],
            d:['get',h,c],
            j:['case_of',f,b,[[0,e]],g],
            a:['tuple',[k,d,j]],
            b:['length',a]},
            'root':a},
        b:{'parameters':[f],'sites':{d:['local',g],c:['literal',k]},'rules':[
            {'patterns':[['con',h,0,[['var',j]]]],'body':c},
            {'patterns':[['var',k]],'body':d}]}}}

def same(a,b):
    if type(a)!=type(b): return False
    if isinstance(a,dict): return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
    if isinstance(a,list): return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    return a==b

def exact(a,b):
    return (same(a,b) and list(a['definitions'])==list(b['definitions'])
            and all(list(d['sites'])==list(b['definitions'][n]['sites']) for n,d in a['definitions'].items()))

def load(name,path):
    p=pathlib.Path(path)
    sys.path.insert(0,str(p.parent))
    spec=importlib.util.spec_from_file_location(name,p)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

if __name__=='__main__':
    p=pathlib.Path('q0400/delivery')
    m=load('explicit',p/'0374/notation.py')
    n=load('alternative',p/'0379/notation.py')
    out=pathlib.Path('q0400-reader')
    ok=0
    for i in range(10):
        g=graph(i)
        (out/f'graph{i}.json').write_text(json.dumps(g,ensure_ascii=False,indent=2)+'\n')
        for name,encode,decode in [('explicit',m.inverse,lambda t:m.parse(t,graph_only=True)[0]),('compact',n.emit_compact,n.parse_compact),('nested',n.emit_nested,n.parse_nested)]:
            try:
                text=encode(g)
                (out/f'{i}-{name}.txt').write_text(text)
                gg=decode(text)
                result=exact(g,gg)
                ok+=result
                print(i,name,'PASS' if result else 'MISMATCH', len(text.encode()))
            except Exception as e:
                print(i,name,'REFUSED',type(e).__name__,str(e))
    print('TOTAL',ok,'/30')
