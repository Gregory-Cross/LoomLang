"""usage: sample.py WORK SRC365 [--show]. Rule: in each graph, definitions by name, every 3rd from the first. A definition already seen in another graph with the same text is listed, not shown."""
import sys,csv,glob,json,collections as C
from panel import load
W,X=sys.argv[1:3];D=glob.glob(W+'/../src/0365*/dot-deliveries/2026*')[0]
cost=C.defaultdict(dict)
for r in csv.DictReader(open(D+'/DEFINITION-COST.tsv'),delimiter='\t'):cost[r['card'],r['definition']][r['category']]=int(r['W'])
def out(g,d):
    f=g[d];S=f['sites']
    def c(s,env):   # text with binders renamed, to see equal arms
        n=S[s];o=n[0]
        if o=='local':return env.get(n[1],n[1].replace(d+'.',''))
        if o=='literal':return"'"+n[1]
        if o=='let':return f'let %{len(env)}={c(n[1],env)}; {c(n[2],{**env,d+"."+s:"%"+str(len(env))})}'
        if o=='case_of':
            a=C.OrderedDict()
            for i,(j,t)in enumerate(n[3]):a.setdefault(c(t,{**env,f'{d}.{s}.b{i}':'%'+str(len(env))}),[]).append(str(j))
            return f'{c(n[1],env)}?{{'+' | '.join(','.join(j)+': '+t for t,j in a.items())+'}'
        if o in('call','prim'):return n[1]+'('+','.join(c(x,env)for x in n[2])+')'
        if o=='tuple':return'<'+','.join(c(x,env)for x in n[1])+'>'
        if o=='case':return f'{n[1]}.{n[2]}({c(n[3],env)})'
        return o+'('+','.join(c(x,env)for x in n[1:])+')'
    def pat(p):return p[1]if p[0]=='var'else f'{p[1]}.{p[2]}'+('('+pat(p[3][0])+')'if p[3]else'')
    if'root'in f:return f'({",".join(f["parameters"])}) '+c(f['root'],{})
    return ' ; '.join(','.join(map(pat,r['patterns']))+' -> '+c(r['body'],{f'{d}.r{i}.{v}':v for v in'xyabnpq'})for i,r in enumerate(f['rules']))
if __name__=='__main__':
    S,_=load(X);done=set();seen={};N=0
    for n,k,f,g,*_ in S:
        if(n,f)in done:continue
        done.add((n,f));q=g['definitions']
        for d in sorted(q)[::3]:
            N+=1;t=out(q,d);print(n,f.replace('.json',''),d,len(q[d]['sites']),cost[n,d]or'no paid event',('same text as in '+seen[d,t])if(d,t)in seen else '');new=(d,t)not in seen;seen.setdefault((d,t),n+' '+f)
            if'--show'in sys.argv and new:print('    ',t[:1500])
    print('sampled',N,'of',sum(len(g['definitions'])for g in{(q[0],q[2]):q[3]for q in S}.values()))
