import json,pathlib,copy
p=pathlib.Path(__file__).parent
base=json.load(open(p/'controls.json'))[0]
docs=[];expected=[]
for W in range(1,12):
 for rho in (3,4,7):
  for C in (0,1,12):
   n=(W+1)//2;v=min(C,W-n)
   d=copy.deepcopy(base);d['start']=f'Height{W}-{rho}-{C}';d['grant']={'W':W,'C':C,'L':10000}
   definitions={}
   for i in range(n):
    k='main' if i==0 else f'f{i}'
    sites={}
    if i<n-1:
     sites['a']=['tuple',[]] if i<C else ['local',k+'.p']
     sites['q']=['call',f'f{i+1}',['a']]
    else:
     sites['q']=['tuple',[]] if W%2==0 and C>=n else ['local',k+'.p']
    root='q'
    if rho>3:
     root='r';xs=[f'p{j}' for j in range(rho-3)]
     sites['r']=['let','q','cold'];sites['cold']=['tuple',xs]
     for x in xs:sites[x]=['literal','two']
    definitions[k]={'parameters':['p'],'root':root,'sites':sites}
   d['program']['definitions']=definitions;docs.append(d);expected.append({'start':d['start'],'largest':rho*n+v})
(p/'heights.json').write_text(json.dumps(docs,separators=(',',':'))+'\n')
(p/'heights-expected.json').write_text(json.dumps(expected,separators=(',',':'))+'\n')
