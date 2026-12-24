import json,sys,glob,collections
rows=[json.loads(l) for f in glob.glob(sys.argv[1]+'.[0-9]*') for l in open(f)]; c=collections.Counter(); show=[]
for r in rows:
    g=r['name'].split('/')[0]; c[g,'starts']+=1; c[g,'same program with record',r['same']]+=1
    if 'not' in r: c[g,'not compiled']+=1; continue
    for o in ('ordinary','linked-exact'):
        x,e,y,v=r[o]; k=e.split(':')[0].split('.')[0]; k=k if k!='stopped' else 'stopped, '+e.split()[1]
        c[g,'note',k,'check says '+{0:'holds',1:'WRONG',3:'not settled'}[y]]+=1
        if y==1 or (y==3): show.append((r['name'],o,e,v[:260]))
for k,v in sorted(c.items(),key=str): print(v,*k,sep='\t')
for s in show[:40]: print(s)
