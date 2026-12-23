import panel,json,copy
t=json.loads((panel.q/'delivery/HAND-CASES.json').read_text())[0]
for W,C,L in ((0,0,0),(2,0,5),(1000,0,5),(1000,2,5),(1000,1000,10)):
 x=copy.deepcopy(t);x.update(W=W,C=C,L=L)
 r=panel.run(panel.translate(x),True,L)
 print(json.dumps({'W':W,'C':C,'L':L,'run':r}),flush=True)
