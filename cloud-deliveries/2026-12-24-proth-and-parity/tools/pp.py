"""Print a Loom program JSON as readable expressions."""
import json,sys
p=json.load(open(sys.argv[1]))
pool=p['pool']
def lit(n):
    v=pool[n]
    return n if not isinstance(v,int) else str(v)
for name,d in p['program']['definitions'].items():
    S=d['sites']
    def e(k,ind):
        s=S[k]; t=s[0]
        if t=='local': return s[1].replace(name+'.','').replace('r0.','').replace('r1.','').replace('r2.','')
        if t=='literal': return lit(s[1])
        if t=='prim': return f"{s[1]}({', '.join(e(a,ind) for a in s[2])})"
        if t=='call': return f"{s[1]}({', '.join(e(a,ind) for a in s[2])})"
        if t=='get': return f"{e(s[1],ind)}[{e(s[2],ind)}]"
        if t=='length': return f"len({e(s[1],ind)})"
        if t=='tuple': return f"<{', '.join(e(a,ind) for a in s[1])}>"
        if t=='case': return f"{s[1]}.{s[2]}({e(s[3],ind)})" if len(s)==4 else json.dumps(s)
        if t=='let': return f"let {k} = {e(s[1],ind)} in\n{' '*ind}{e(s[2],ind)}"
        if t=='case_of':
            out=f"case {e(s[1],ind+2)} of {s[2]}"
            for i,(num,b) in enumerate(s[3]):
                out+=f"\n{' '*(ind+2)}| {num} [{k}.b{i}] -> {e(b,ind+4)}"
            if s[4] is not None: out+=f"\n{' '*(ind+2)}| _ -> {e(s[4],ind+4)}"
            return out
        return json.dumps(s)
    if 'root' in d:
        print(f"{name}({', '.join(d['parameters'])}) =\n  {e(d['root'],2)}\n")
    else:
        print(f"{name}({', '.join(d['parameters'])}) by rules:")
        for i,r in enumerate(d['rules']):
            print(f"  r{i} {json.dumps(r['patterns'])} ->\n    {e(r['body'],4)}")
        print()
print('entry', p['program']['entry']); print('pool', json.dumps(pool)); print('decl', p['declarations'])
