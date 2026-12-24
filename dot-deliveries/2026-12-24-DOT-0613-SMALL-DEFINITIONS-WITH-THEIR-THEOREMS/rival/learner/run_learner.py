#!/usr/bin/env python3
import sys,json,pathlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent.parent/'delivery'))
import native
d=json.loads((P/'with-all.json').read_text());p={k:d[k] for k in ('pool','program','declarations','builtin_pool')}
rows=[]
for label,args,want in [('healthy',[3,2],'option.1(7)'),('out-of-range',[3,3],'option.1(0)'),('wrong-mask',[('tuple',),2],'option.0(⟨⟩)'),('wrong-bit',[3,('tuple',)],'option.0(⟨⟩)')]:
 s=native.start(p,args);s['start']='learner-'+label
 r=native.run(s,sys.argv[1],sys.argv[2]);rows.append({'label':label,'args':args,'expected':want,**r,'matches':r['complete'] and r['result']==want})
 print(label,r['result'],r['paid'],flush=True)
 (P/'MEASUREMENTS.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
