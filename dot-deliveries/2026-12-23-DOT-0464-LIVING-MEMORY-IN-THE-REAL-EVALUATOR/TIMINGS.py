import panel,json,copy,os
for n in (16,32,64,128,256):
 t=copy.deepcopy(panel.read_archive('draws.jsonl')[0]);t['id']='timed'+str(n);t['pool']['a']=n;t['W']=10000000;t['C']=10000000;t['L']=None
 g=t['defs']['g']['sites'];k=next(k for k,v in g.items() if v[0]=='analysis');g['missingElse']=['literal','z'];g[k][4]='missingElse'
 doc=panel.translate(t)
 a=panel.run(doc,False);b=panel.run(doc,True)
 def compact(r):return {k:r.get(k) for k in ('rc','sha','seconds','bytes','projection','peak','paid','timeout','stderr_other')}
 print(json.dumps({'n':n,'off':compact(a),'on':compact(b),'equal':a.get('sha')==b.get('sha') and a.get('sha') is not None}),flush=True)
