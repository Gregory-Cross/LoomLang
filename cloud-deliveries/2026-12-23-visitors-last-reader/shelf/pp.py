# program.json as nested expressions
import json,sys
t=json.load(open(sys.argv[1]));P=t['pool']
def lit(k):
    v=P[k]
    if type(v) is int:return str(v)
    if v[0]=='tuple':return '<'+','.join(map(lit,v[1]))+'>'
    return f'{v[1]}.{v[3]}({lit(v[4])})'
def show(d,s,ind):
    e=D[d]['sites'][s];k=e[0];g=lambda x,i=0:show(d,x,ind+i);nl='\n'+'  '*ind
    if k=='local':return e[1].replace(d+'.','',1)
    if k=='literal':return lit(e[1])
    if k=='let':return f'let {s} = {g(e[1],1)}{nl}{g(e[2])}'
    if k=='call':return e[1]+'('+', '.join(g(x) for x in e[2])+')'
    if k=='tuple':return '<'+', '.join(g(x) for x in e[1])+'>'
    if k=='length':return f'len({g(e[1])})'
    if k=='get':return f'{g(e[1])}[{g(e[2])}]'
    if k=='case':return f'{e[1]}.{e[2]}({g(e[3])})'
    if k=='prim':return f'({g(e[2][0])} {dict(add="+",sub="-",compare="<=>")[e[1]]} {g(e[2][1])})'
    if k=='case_of':
        o=f'case[{s}] {g(e[1],1)} of {e[2]}'
        for i,(n,b) in enumerate(e[3]):o+=nl+f'  .{n}: '+g(b,2)
        return o+(nl+'  else: '+g(e[4],2) if e[4] else '')
    raise SystemExit(e)
D=t['program']['definitions'];print('entry',t['program']['entry'],t['declarations'])
for d,v in D.items():
    if 'root' in v and v['root']:print(f"\n{d}({', '.join(v['parameters'])}) =\n  "+show(d,v['root'],1))
    else:
        print(f"\n{d}({', '.join(v['parameters'])}) by rules")
        for r in v['rules']:print('  ',json.dumps(r['patterns']),'->',show(d,r['body'],2))
