import panel,json,copy
for t,a in zip(panel.read_archive('draws.jsonl'),panel.read_archive('first.jsonl')):
 if int(t['id'])%10:continue
 d=panel.translate(t);r0=panel.run(d,True,t['L'])
 changed=copy.deepcopy(t)
 g=changed['defs']['g']['sites'];k=next(k for k,v in g.items() if v[0]=='analysis');g['missingElse']=['literal','z'];g[k][4]='missingElse'
 d1=panel.translate(changed);r1=panel.run(d1,True,t['L'])
 def compact(r):return {k:r.get(k) for k in ('rc','sha','peak','stop','projection','paid','stderr_other')}
 print(json.dumps({'id':t['id'],'model_peak':a['peak'],'model_outcome':a['outcome'],'original':compact(r0),'coverage-added':compact(r1)}),flush=True)
