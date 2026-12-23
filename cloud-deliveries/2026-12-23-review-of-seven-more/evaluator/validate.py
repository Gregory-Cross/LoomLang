import sys,json,glob,os,loomrun,collections
E=sys.argv[1]+'/compiler/m2/editions/E3/'
c=json.load(open(E+'checks.json')); n=collections.Counter()
rows={}
rows.update({k:(E+v['file'],v) for k,v in c['examples'].items()})
for d in('derived_predictions',):
    rows.update({k:(E+'derived/'+k+'.json',v) for k,v in c[d].items()})
for k,(f,v) in rows.items():
    if not os.path.exists(f): n['nofile']+=1; print('nofile',k); continue
    r=loomrun.run(open(f,'rb').read(),'linked-exact')
    if r['status'] in('tool-error','pre-entry'): n[r['status']]+=1; print(k,r['status'],v.get('outcome'),v.get('paid'),r['stderr'][:80]); continue
    ok=r['paid']==v.get('paid'); n['ok' if ok else 'BAD']+=1
    if not ok: print('BAD',k,r['paid'],v.get('paid'),r['status'])
print(n)
