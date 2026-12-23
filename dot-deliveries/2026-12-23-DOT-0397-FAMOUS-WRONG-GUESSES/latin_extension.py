import json,sys,time,resource
from pathlib import Path
from checkers import *
sys.setrecursionlimit(100000)
P=Path(sys.argv[1]);x=next(r for r in json.loads((P/'PANEL.json').read_text())if r['kind']=='latin' and r['name']=='historic')
for b in (False,True):
 d=start('latin',x['input'],'historic',b);m=Meter(d,cap=1500000);t=time.monotonic()
 try:o=m.run();status='complete'
 except (Cut,RecursionError) as e:o=None;status='incomplete:'+str(e)
 print(json.dumps({'builtin':b,'out':o,'expected':2,'status':status,'W':m.W,'C':m.C,'events':m.E,'rows':dict(m.rows),'seconds':time.monotonic()-t}),flush=True)
