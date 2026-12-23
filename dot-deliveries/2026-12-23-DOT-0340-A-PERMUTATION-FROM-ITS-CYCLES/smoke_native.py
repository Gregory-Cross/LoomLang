import json,sys
from pathlib import Path
from model import measure,render,unlist,YES
from transport import make_doc
from native import capture
exe,lock,rawdir=sys.argv[1:];rawdir=Path(rawdir)
from oracle import panel
p=panel()
for g in [p['good'][0],next(g for g in p['good'] if g['parts']==[1,2,3])]:
    for which,root in [('constructor',g['parts']),('checker',[g['parts'],g['word']])]:
        d=make_doc(which,root,g['id']);v,m=measure(d)
        a=capture(exe,lock,d,rawdir/(which+'-'+g['id']))
        print(json.dumps({'arm':which,'model':m,'expected':render(v),'actual':a},ensure_ascii=False),flush=True)
        assert a['outcome']=='return' and a['result']==render(v) and all(a[k]==m[k] for k in ['W','C','events']),a
