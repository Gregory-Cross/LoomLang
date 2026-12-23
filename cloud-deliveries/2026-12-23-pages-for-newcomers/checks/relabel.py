import json,sys
d=json.load(open(sys.argv[1])); p=d['pool']; f=lambda x:json.dumps(x,ensure_ascii=False)
new={}
for l,v in p.items():
    new[l]=l
    if l[0]=='v' and l[1:].isdigit():
        if isinstance(v,int): new[l]=f"n{v}"
        elif v[0]=='case' and v[1]=='signed': new[l]=('+' if v[3]==0 else '-')+str(p[v[4]])
new.update(v0015="row 1",v0020="row 2",v0027="row 3",v0028="left sides",v0029="right sides",v0031="multipliers",v0032="certificate",v0033="system and certificate")
assert len(set(new.values()))==len(new)
def ren(v): return v if isinstance(v,int) else [v[0],[new[x] for x in v[1]]] if v[0]=='tuple' else [*v[:4],new[v[4]]]
def lit(s): return ["literal",new[s[1]]] if s[0]=="literal" else s
q={new[l]:ren(v) for l,v in p.items()}
defs=d['program']['definitions']
for x in defs.values(): x['sites']={k:lit(s) for k,s in x['sites'].items()}
d.update(batch="mine",start="no-solution",pool=q,admissions={"input":"system and certificate"},offered=["input"],builtin_pool=[new[l] for l in d['builtin_pool']])
def defn(n,x):
    head=",\n".join(f'        {f(k)}: {f(v)}' for k,v in x.items() if k!='sites')
    return f'      {f(n)}: {{\n{head},\n        "sites": {{\n'+",\n".join(f'          {f(k)}: {f(v)}' for k,v in x['sites'].items())+'\n        }\n      }'
out="{\n"
for i,(k,v) in enumerate(d.items()):
    if k=='pool': b="{\n"+",\n".join(f'    {f(a)}: {f(c)}' for a,c in v.items())+"\n  }"
    elif k=='program': b='{\n    "entry": '+f(v['entry'])+',\n    "definitions": {\n'+",\n".join(defn(n,x) for n,x in v['definitions'].items())+"\n    }\n  }"
    else: b=f(v)
    out+=f'  {f(k)}: {b}'+(",\n" if i<len(d)-1 else "\n")
out+="}\n"; assert json.loads(out)==d and list(json.loads(out)['pool'])==list(q)
open(sys.argv[2],'w').write(out)
