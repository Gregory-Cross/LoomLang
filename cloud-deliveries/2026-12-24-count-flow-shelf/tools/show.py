"""Print a program document readably: python3 show.py program.json"""
import json,sys
d=json.load(open(sys.argv[1]));P=d['pool'];D=d['program']['definitions']
def val(k):
    v=P[k]
    if type(v) is int:return str(v)
    if v[0]=='tuple':return '<'+','.join(map(val,v[1]))+'>'
    return f'{v[1]}.{v[3]}({val(v[4])})'
def loc(n,x):
    return x[len(n)+1:] if x.startswith(n+'.') else x
def e(n,s,ind):
    r=D[n]['sites'][s];k=r[0];f=lambda t:e(n,t,ind)
    if k=='local':return loc(n,r[1])
    if k=='literal':return "'"+val(r[1])
    if k=='prim':return f'{r[1]}({", ".join(map(f,r[2]))})'
    if k=='call':return f'{r[1]}[{", ".join(map(f,r[2]))}]'
    if k=='get':return f'{f(r[1])}@{f(r[2])}'
    if k=='length':return f'len({f(r[1])})'
    if k=='tuple':return '<'+', '.join(map(f,r[1]))+'>'
    if k=='case':return f'{r[1]}.{r[2]}({f(r[3])})'
    nl='\n'+'  '*(ind+1)
    if k=='let':return f'let {s} = {f(r[1])}{nl}{e(n,r[2],ind)}'
    if k=='case_of':
        b=[f'{nl}{i} {s}.b{j} -> {e(n,t,ind+1)}' for j,(i,t) in enumerate(r[3])]
        if r[4] is not None:b.append(f'{nl}else -> {e(n,r[4],ind+1)}')
        return f'case {r[2]} {f(r[1])} of'+''.join(b)
    raise ValueError(r)
def pat(p):return p[1] if p[0]=='var' else f'{p[1]}.{p[2]}'+(''.join('('+pat(q)+')' for q in p[3]))
print('choices',d['declarations'],'entry',d['program']['entry'],'defs',len(D),'sites',sum(len(x['sites']) for x in D.values()))
for n,x in D.items():
    if 'rules' in x:
        for r in x['rules']:print(f'{n}[{", ".join(map(pat,r["patterns"]))}] = {e(n,r["body"],1)}')
    else:print(f'{n}({", ".join(x["parameters"])}) = {e(n,x["root"],1)}')
