import panel,json
for n in (32,64,128,256):
 t={'id':'wide-'+str(n),'W':10000,'C':10000,'L':None,'pool':{'a':2},'entry':'f','arg':'a','defs':{'f':{'params':['p'],'root':'o','sites':{f'a{i}':['local','p'] for i in range(n)}}}}
 t['defs']['f']['sites']['o']=['tuple',[f'a{i}' for i in range(n)]]
 for l in (None,2*n+2):
  r=panel.run(panel.translate(t),True,l)
  print(json.dumps({'n':n,'L':l,'result':{k:r.get(k) for k in ('rc','peak','stop','paid','bytes','sha','timeout')}}),flush=True)
