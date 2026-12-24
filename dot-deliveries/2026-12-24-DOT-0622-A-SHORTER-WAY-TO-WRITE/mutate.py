"""Eight data-only parser faults; no evaluator runs on mutants."""
import sys,importlib.util,json,hashlib,re
from pathlib import Path
q=Path(sys.argv[1]);w=Path(sys.argv[2]);out=w/'mutants';out.mkdir()
source=(q/'delivery/short.py').read_text()
faults=[
 ('F1',"guard wrong ordinal","[[j,name(v[3],l)]]","[[j+1,name(v[3],l)]]","shelf02"),
 ('F2',"direct comparison reversed","ss[t]=['prim','compare',[v[1],v[3]]]","ss[t]=['prim','compare',[v[3],v[1]]]","guard"),
 ('F3',"range iteration decrements using add","'dec':prim('sub','n2','one')","'dec':prim('add','n2','one')","range"),
 ('F4',"tuple field operands reversed","'field':['get',n('t2'),n('i2')]","'field':['get',n('i2'),n('t2')]","tuple"),
 ('F5',"fresh site collision suffix absent","if stem not in used:used.add(stem);return stem","if True:used.add(stem);return stem","collision"),
 ('F6',"generated guard compare omitted from map","mapline(l,f'/program/definitions/{f}/sites/{t}')","pass","guard-map"),
 ('F7',"signed zero passes JSON lexical natural check","parse_int=lambda x:number(x,l)","parse_int=int","N4"),
 ('F8',"call arity refused check removed","need(len(v[2])==len(defs[v[1]]['parameters']),l,'call arity mismatch');","", "arity-control"),
]
rows=[]
for fid,desc,a,b,case in faults:
 assert source.count(a)==1,(fid,source.count(a))
 p=out/(fid+'.py');p.write_text(source.replace(a,b));rows.append({'id':fid,'description':desc,'before':a,'after':b,'case':case,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(out/'FILES.json').write_text(json.dumps(rows,indent=2)+'\n')
