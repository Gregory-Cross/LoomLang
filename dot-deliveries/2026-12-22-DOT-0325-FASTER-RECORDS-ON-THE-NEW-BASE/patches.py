"""Exact prior clean/literal transformations plus one-place standard macro arm."""
import importlib.util,pathlib,re,difflib,sys,json
P=pathlib.Path
spec=importlib.util.spec_from_file_location('prior',P(__file__).with_name('patches-0315.py'))
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
# Deliberately no balance patch in any arm. The argument audit of current
# P calls confirms all operands are pure string-pointer reads or ternaries.
def macro(s):
    return prior.once(s,'#define P(x) put(l,(x))','#define P(x) append(l,(x),strlen((x)))')
FUN={'baseline':lambda s:s,'clean':prior.clean,'literal':prior.literal,'macro':macro,
     'clean-literal':lambda s:prior.literal(prior.clean(s)),
     'clean-macro':lambda s:macro(prior.clean(s))}
def transform(arm):return lambda b:FUN[arm](b.decode()).encode()
TOK=re.compile(r'/\*.*?\*/|//[^\n]*|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|[A-Za-z_]\w*|[^\s]',re.S)
def audit(root):
    out=[]
    for file in ('a1_records.c','a1_analysis.h','a1_case.h','a1_order.h'):
        s=(root/file).read_text();ts=list(TOK.finditer(s))
        for i,t in enumerate(ts[:-1]):
            if t.group()!='P' or ts[i+1].group()!='(':continue
            line=s.count('\n',0,t.start())+1
            if s[s.rfind('\n',0,t.start())+1:t.start()].lstrip().startswith('#define'):continue
            k=i+2;depth=1
            while depth:
                if ts[k].group()=='(':depth+=1
                elif ts[k].group()==')':depth-=1
                k+=1
            a=s[ts[i+1].end():ts[k-1].start()]
            literal=bool(re.fullmatch(r'"(?:[^"\\]|\\.)*"',a))
            out.append(dict(file=file,line=line,argument=a,literal=literal))
    return out
if __name__=='__main__':
    root,out=map(P,sys.argv[1:]);s=(root/'a1_records.c').read_text()
    for arm,fn in FUN.items():
        if arm=='baseline':continue
        b=fn(s)
        patch=''.join(difflib.unified_diff(s.splitlines(True),b.splitlines(True),'a/compiler/m2/runtime/a1_records.c','b/compiler/m2/runtime/a1_records.c'))
        (out/(arm+'.patch')).write_text(patch)
    x=audit(root)
    (out/'P-AUDIT.json').write_text(json.dumps(x,indent=2)+'\n')
    print('P audited',len(x),'literal',sum(r['literal'] for r in x),'other',sum(not r['literal'] for r in x))
