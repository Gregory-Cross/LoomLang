import gzip,json,re,glob,collections
import sys;R=sys.argv[1]+'/'  # the repository; run in a folder that holds E3
keys=collections.Counter();vals=collections.Counter();where={}
CONST={'access','phase','kind','route','method','sweep','classification','expression','reason','limiting_scope','axis','event','transition','selection','scheduled_stage','size_pass','origin','position_check','result_source'}
def walk(x,p):
    if isinstance(x,dict):
        for k,v in x.items():
            if p and p[-1] in('choices','head_coverage','later_readable_state') : continue
            keys[k]+=1;where.setdefault(k,'/'.join(q for q in p if q!='#'))
            if k in CONST and isinstance(v,str): vals[k+'='+v]+=1
            walk(v,p+[k])
    elif isinstance(x,list):
        for v in x: walk(v,p+['#'])
for l in gzip.open('E3/tests/records-decided.jsonl.gz','rt'):
    for r in json.loads(l)[2].rstrip('\n').split('\n'): walk(json.loads(r),[])
page=open('E3/EDITION.md').read()+open('E3/descriptor.json').read()+open('E3/BYTE-CASES.md').read()+open('E3/byte-cases.json').read()
pi=open(R+'reference/ocaml/PROGRAM-INPUT.md').read()
sp=''.join(open(f,errors='replace').read() for f in glob.glob(R+'docs/spec/evaluator/*')if f.endswith(('.md','.json')))
has=lambda w,t:re.search(r'(?<![\w-])'+re.escape(w)+r'(?![\w-])',t) is not None
print(len(keys),'member names')
for title,L in(('KEYS',list(keys)),('VALUES',list(vals))):
    out=collections.defaultdict(list)
    for k in L:
        w=k.split('=',1)[1] if '=' in k else k
        c='page' if has(w,page) else 'PROGRAM-INPUT' if has(w,pi) else 'docs/spec/evaluator' if has(w,sp) else 'NOWHERE'
        out[c].append(k+(' ('+where[k]+')' if k in where and '=' not in k else ''))
    for c in out: print(title,c,len(out[c]),'' if c=='page' else sorted(out[c]))
