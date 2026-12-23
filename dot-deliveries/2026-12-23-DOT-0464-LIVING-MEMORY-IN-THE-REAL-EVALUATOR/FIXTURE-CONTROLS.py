import json,copy,panel
a=json.loads((panel.q/'inputs/reference/ocaml/a3b-program-starts.json').read_text())
for d in a:
 for obs in ('ordinary','linked-exact'):
  off=panel.run(d,False,obs=obs);on=panel.run(d,True,obs=obs)
  print(json.dumps({'id':d['start'],'profile':d['context']['descriptors']['profile'],'observer':obs,'same':(off.get('rc'),off.get('sha'))==(on.get('rc'),on.get('sha')),'off':{k:off.get(k) for k in ('rc','sha','projection','stderr_other')},'on':{k:on.get(k) for k in ('rc','sha','peak','projection','stderr_other')}}),flush=True)
# Small dead-held case as lexical scope retention independent of use liveness.
t={'id':'dead-held','W':1000,'C':1000,'L':None,'pool':{'a':2},'entry':'f','arg':'a','defs':{'f':{'params':['p'],'root':'t','sites':{'x':['local','p'],'i':['tuple',['x']],'a':['local','p'],'t':['let','y','i','a']}}}}
print(json.dumps({'id':'dead-held','run':panel.run(panel.translate(t),True)}),flush=True)
# Width 512; cap enough for this tiny case. 
d=t['defs']['f'];d['sites']={f'a{i}':['local','p'] for i in range(512)}
d['sites']['o']=['tuple',[f'a{i}' for i in range(512)]];d['root']='o';t['id']='wide-held'
for limit in (None,1026):
 r=panel.run(panel.translate(t),True,limit)
 print(json.dumps({'id':'wide-held','limit':limit,'run':{k:v for k,v in r.items() if k!='live'}}),flush=True)
