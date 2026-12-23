"""Calibrate candidate wire shape table from sealed right records, map field to static source locations.
The table does not confer semantic validity and is a candidate source map, not reachability proof.
"""
import sys,json,collections,pathlib
from stored import *
I=pathlib.Path(sys.argv[1]); S=json.load(open(sys.argv[2]));O=pathlib.Path(sys.argv[3])
# Group per stable protocol discriminants where source assigns them. Dynamic case/binder names never discriminants.
def disc(x,path):
    if path=='$':return 'kind='+str(x.get('kind'))+(':'+x.get('event','') if x.get('kind')=='private-event' else ':'+x.get('transition','') if x.get('kind')=='private-structure' else '')
    for k in ('phase','access','kind','route'):
        if type(x.get(k))is str:return k+'='+x[k]
    return ''
def dtype(x):
    return 'null' if x is None else 'bool' if type(x)is bool else 'natural' if type(x)is int and x>=0 else 'number' if type(x)is int else 'string' if type(x)is str else 'array' if type(x)is list else 'object' if type(x)is dict else 'other'
maps={'choices','head_coverage'}
# Use exact path within a record-kind/event discriminator; add fallback source-path grouping for general nested objects.
def visit(x,p,root,s):
    if type(x)is dict:
        if p.rsplit('/',1)[-1] in maps:
            v=s.setdefault(root+'|'+p,{'dynamic_map':p.rsplit('/',1)[-1],'value_types':set(),'keys':{},'variants':set(),'seen':0});v['seen']+=1;v['value_types'].update(dtype(y) for y in x.values());return
        key=root+'|'+p+'|'+disc(x,p)
        v=s.setdefault(key,{'keys':{},'variants':set(),'seen':0})
        v['seen']+=1;v['variants'].add(tuple(sorted(x)))
        for a,b in x.items():
            v['keys'].setdefault(a,{'types':set(),'fixed':set()});v['keys'][a]['types'].add(dtype(b))
            # fixed words only when explicitly named in source via str or discriminants, and not user text fields.
            if type(b)is str and a in {'kind','observer','event','transition','access','phase','route','result_source','classification','method','axis','limiting_scope','scheduled_stage','after','origin','operation','category','cause','detail','reason','selection','state','timing'}:
                if a not in ('cause','detail') or root.startswith('kind=pre-entry'):v['keys'][a]['fixed'].add(b)
            visit(b,p+'/'+a,root,s)
    elif type(x)is list:
        for y in x:visit(y,p+'/*',root,s)
def pack(x):
    if type(x)is set:return sorted(x)
    raise TypeError(x)
s={};c=collections.Counter();unique=set();sample={}
for label,d,raw,tag,obs in banks(I):
    a=parse(raw)
    if not e3(d,a) or not a or tag!='right':continue
    for x in a:
        if type(x)is not dict or x.get('kind') not in ('private-event','private-structure','public-projection','pre-entry'):continue
        root=disc(x,'$');visit(x,'$',root,s);c[root]+=1
for k,v in s.items():
    if 'dynamic_map'in v:continue
    for a,x in v['keys'].items():
        x['source']=S['program_fields'].get(a,[])
        x['page']=S['page_presence'].get(a,{})
        if not x['source']:x['other_source']=S['other_module_candidates'].get(a,[])
        if not x['source'] and not x.get('other_source'):print('unlocated',k,a)
O.write_text(json.dumps(s,default=pack,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
print('paths',len(s),'records',sum(c.values()),'roots',c)
