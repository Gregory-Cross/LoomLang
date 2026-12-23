from pathlib import Path
exec((Path(__file__).resolve().parent/'test.py').read_text().split('docs=[]')[0])
cases=[]
d=read('rules');d['program']['definitions']['f']['rules'][1]['patterns']=[['con','tag',1,[['var','x']]]]
cases.append(('no-unrestricted',d,None))
d=read('self');d['context']['descriptors']['profile']='a3a-pair';cases.append(('analysis-profile',d,None))
d=read('shared');d['program']['definitions']['u']={'parameters':[],'root':'r','sites':{'r':['case_of','c','order',[[0,'a']],'b'],'c':['prim','compare',['x','y']],'x':['literal','one'],'y':['literal','zero'],'a':['literal','one'],'b':['literal','zero']}}
cases.append(('void-pass-prologue',d,None))
d=read('shared');cases.append(('unused-label-after-entry',d,lambda s:s.replace('if(!a1_step(r,&f,0)) goto stop;\n','if(!a1_step(r,&f,0)) goto stop;\nbody:\n',1)))
for name,d,edit in cases:
 try:
  c=emit(d)
  if edit:
   m=edit(c.decode()).encode();assert m!=c;c=m
  log('EXTRA',dict(id=name,old=both(d,c)[0],new=both(d,c)[1],sha256=sha(c)))
  (W/(name+'.c')).write_bytes(c);(W/(name+'.json')).write_bytes(a1_emit.written(d))
 except Exception as e:log('EXTRA',dict(id=name,emitter=str(e)[:180]))
