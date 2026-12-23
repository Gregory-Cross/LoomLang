import panel,json,copy
t=json.loads((panel.q/'delivery/HAND-CASES.json').read_text())[0]
for stage in ('before-quote','hold','commit'):
 d=panel.translate(t);d['context']['schedule']={'selection':['f','o',1],'after':stage,'cause':'trial-stop'}
 for active in (False,True):
  r=panel.run(d,active)
  print(json.dumps({'stage':stage,'active':active,'r':r}),flush=True)
