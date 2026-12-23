from pathlib import Path
exec((Path(__file__).resolve().parent/'test.py').read_text().split('docs=[]')[0])
for n,sites in enumerate([
 {'r':['get','t','z'],'t':['tuple',['x','y']],'x':['local','d.p'],'y':['literal','one'],'z':['literal','zero']},
 {'r':['length','t'],'t':['tuple',['x','y']],'x':['local','d.p'],'y':['literal','one']}]):
 d=read('shared');d['start']='op-r1-'+str(n);d['program']['definitions']['d']={'parameters':['p'],'root':'r','sites':sites};d['context']['descriptors']['profile']='a3a-pair'
 try:c=emit(d);log('FORMS-R1',dict(start=d['start'],source=sha(c),old=both(d,c)[0],new=both(d,c)[1]))
 except Exception as e:log('FORMS-R1',dict(start=d['start'],emit_refusal=str(e)))
