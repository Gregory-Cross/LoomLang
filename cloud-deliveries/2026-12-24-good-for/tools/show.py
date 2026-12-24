"""Print a program's definitions as expressions, from the JSON alone."""
import json,sys
d=json.load(open(sys.argv[1]));p=d['program'];pool=d['pool']
def val(l,k=0):
    v=pool[l]
    if isinstance(v,int):return str(v)
    if v[0]=='tuple':return '<'+','.join(map(val,v[1]))+'>'
    if v[0]=='case':return f"{v[1]}.{v[3]}({val(v[4])})"
    return l
def pat(q):
    return q[1] if q[0]=='var' else ('_' if q[0]=='wild' else f"{q[1]}.{q[2]}[{','.join(map(pat,q[3]))}]" if q[0]=='con' else json.dumps(q))
OPS={'add':'+','sub':'-','mul':'*','and':'&','or':'|','xor':'^','shl':'<<','shr':'>>','divmod':'divmod','compare':'<=>'}
def ex(s,name,site,ind):
    e=s[site];k=e[0];nl='\n'+'  '*ind
    r=lambda x,i=ind:ex(s,name,x,i)
    if k=='local':return e[1].split('.',1)[1]
    if k=='literal':return val(e[1])
    if k=='prim':return f"({r(e[2][0])} {OPS[e[1]]} {r(e[2][1])})"
    if k=='call':return f"{e[1]}({', '.join(map(r,e[2]))})"
    if k=='get':return f"{r(e[1])}[{r(e[2])}]"
    if k=='length':return f"len({r(e[1])})"
    if k=='tuple':return '<'+', '.join(map(r,e[1]))+'>'
    if k=='case':return f"{e[1]}.{e[3]}({r(e[4])})" if len(e)>4 else json.dumps(e)
    if k=='let':return f"let {site} = {r(e[1])}{nl}{r(e[2])}"
    if k=='case_of':
        o=f"case {r(e[1])} of {e[2]}"
        for a,b in e[3]:o+=f"{nl}  {a} -> {r(b,ind+2)}"
        if e[4]:o+=f"{nl}  else -> {r(e[4],ind+2)}"
        return o
    return json.dumps(e)
print('pool',{k:val(k) for k in pool});print('entry',p['entry'],'definitions',len(p['definitions']),'sites',sum(len(x['sites']) for x in p['definitions'].values()),'declarations',d.get('declarations'))
for n,x in p['definitions'].items():
    print(f"\n{n}({', '.join(x['parameters'])}) =   [{len(x['sites'])} sites]")
    if 'root' in x:print('  '+ex(x['sites'],n,x['root'],1))
    else:
        for r in x['rules']:print('  rule',', '.join(map(pat,r['patterns'])),'->',ex(x['sites'],n,r['body'],2))
