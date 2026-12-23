import json,glob,os,sys
T=sys.argv[1]
rows=[]
for f in sorted(glob.glob(T+'/cases/starts/*/*.json')):
    d=json.load(open(f)); ops=set(); ruled=set()
    for n,x in d['program']['definitions'].items():
        if 'rules' in x: ruled.add(n)
        for s in x['sites'].values():
            if s[0]=='prim': ops.add(s[1])
    rows.append((os.path.basename(f)[:-5],os.path.basename(os.path.dirname(f)),sorted(ops),bool(ruled)))
print(len(rows),{k:sum(r[1]==k for r in rows) for k in {r[1] for r in rows}})
for r in rows:
    if r[1]=='programs' or r[3]: print(*r)
