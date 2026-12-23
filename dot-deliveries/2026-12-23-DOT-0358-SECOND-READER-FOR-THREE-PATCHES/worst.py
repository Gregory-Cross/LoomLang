import json,pathlib,copy
p=pathlib.Path(__file__).parent
template=json.load(open(p/'performance.json'))[0]
out=[]
for depth in (1024,2048,4096,8192,16384):
 d=copy.deepcopy(template);d['start']=f'wide{depth}'
 sites={'root':['case_of','s','option',[[0,'a'],[1,'n0']],None],'s':['local','main.p'],'a':['literal','two']}
 for i in range(depth): sites[f'n{i}']=['prim','add',[f'n{i+1}',f'n{i+1}']]
 sites[f'n{depth}']=['literal','two']
 d['program']['definitions']['main']['sites']=sites
 d['grant']['L']=depth+10
 out.append(d)
for i,g in enumerate([{'W':0,'C':0,'L':10000},{'W':10,'C':0,'L':0}]):
 d=copy.deepcopy(json.load(open(p/'performance.json'))[-5]);d['start']=f'zero{i}';d['grant']=g;out.append(d)
(p/'worst.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
