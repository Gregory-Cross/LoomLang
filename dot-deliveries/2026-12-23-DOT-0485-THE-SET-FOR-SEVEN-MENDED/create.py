import json, pathlib, hashlib
P=pathlib.Path(__file__).resolve().parent
def doc(n,x,y,op,W=1000,C=1000,stop=None):
 pool={'x':x};yk='x' if y==x else 'y'
 if y!=x:pool[yk]=y
 return dict(admissions={'h':'x'},batch='DOT0485',builtin_pool=[],context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption' if stop is None else dict(after=stop,cause='test',selection=['d','r',1]),scope='serial-root'),declarations=[],grant=dict(W=W,C=C),offered=['h'],pool=pool,program=dict(entry='d',definitions={'d':dict(parameters=['p'],root='r',sites={'a':['local','d.p'],'b':['literal',yk],'r':['prim',op,['a','b']]})}),selection=['d','r',1],start=n)
docs=[]; predictions=[]
def add(d,pred):docs.append(d);predictions.append((d['start'],pred))
# W in chapter means available at event; grant includes 3 prefix. Reader had separate grant controls.
add(doc('gap01',2,3,'divmod',80,0),'work shortage at funded row (available 77, quote 78), width interval 5..6, no size pass')
add(doc('gap02',2,3,'divmod',81,5),'funded division returns (0,2) requires c=6, therefore construction shortage 1 after SizePass')
add(doc('gap03',1,2,'divmod',0,0),'entry work refusal, no target quote')
d=doc('gap04',7,1,'divmod');s=d['program']['definitions']['d']['sites'];s.update(b=['prim','sub',['v','v']],v=['literal','y']);add(d,'computed zero, divisor zero row, returns (0,7), no pool zero')
d=doc('gap05',1,1,'xor');s=d['program']['definitions']['d']['sites'];s.update(r=['prim','xor',['u','u']],u=['prim','add',['a','b']],b=['local','d.p']);add(d,'shared occurrence evaluated twice, fresh Add result each, XOR returns formed 0')
add(doc('gap06',0,2**100,'shl',13,0),'certified work stop; no digit/size pass, point and interval symbolic')
add(doc('gap07',1,4,'shr',1000,0),'far shr sized work hold, header size1, no SizePass, construction short')
d=doc('gap08',1,7,'and',1000,1000);f=d['program']['definitions'];f['d']['sites']['r']=['call','f',['a','b']];f['f']={'parameters':['u','v'],'rules':[{'patterns':[['var','u'],['var','v']],'body':'r'}],'sites':{'a':['case','option',1,'i'],'i':['local','f.r0.u'],'b':['local','f.r0.v'],'r':['prim','and',['a','b']]}};d['context']['schedule']=dict(after='before-quote',cause='test',selection=['f','r',1]);d['selection']=['f','r',1];add(d,'rule body before-quote after case formation; ends HostStop, no target quote')
d=doc('gap09',2,3,'divmod',1000,1000,'hold');f=d['program']['definitions']['d'];f['root']='o';f['sites'].update(o=['case_of','r','option',[[0,'z']], 'j'],z=['literal','x'],j=['literal','y']);add(d,'analysis subject evaluation stops funded division under hold, releases full hold, no formed division result')
d=doc('gap10',1,1,'or',1000,1000,'commit');f=d['program']['definitions']['d'];f['root']='l';f['sites'].update(l=['let','i','r'],i=['local','d.p'],a=['tuple',['z']],z=['local','d.p']);add(d,'wrong kind in let body at Commit; none and paid work, scheduled stop not result')
# Ten proposed combinations, distinct contexts/boundaries; census comparison to old not assumed.
for i,(op,x,y,ctx,stop,pred) in enumerate([
 ('mul',2,3,'tuple','hold','inner product FullHold release, outer tuple pending'),
 ('xor',3,3,'tuple','commit','formed zero commit survives, outer tuple not formed'),
 ('shl',0,5,'let','hold','size 1 for zero, release full hold'),
 ('shr',8,3,'let','commit','near right shift gives1, committed before stop'),
 ('and',2,3,'analysis','before-quote','no target quote or analysis branch'),
 ('or',2,1,'analysis','commit','target commit preserved, no branch selection'),
 ('divmod',4,0,'tuple','hold','zero division paired hold, no formation'),
 ('divmod',1,4,'let','hold','short paired row hold, no SizePass'),
 ('mul',1,1,'analysis','commit','formed one then stop before analysis selection'),
 ('shr',2,8,'tuple','hold','far header-size work hold, no size pass')],11):
 d=doc('gap%02d'%i,x,y,op,1000,1000,stop);f=d['program']['definitions']['d'];s=f['sites']
 if ctx=='tuple':f['root']='outer';s['outer']=['tuple',['a','r']]
 if ctx=='let':f['root']='outer';s['outer']=['let','i','r'];s['i']=['local','d.p']
 if ctx=='analysis':f['root']='outer';s['outer']=['case_of','r','option',[[0,'z']],'j'];s['z']=['literal','x'];s['j']=['local','d.p']
 add(d,pred)
(P/'NEW-STARTS.jsonl').write_text(''.join(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n' for d in docs))
(P/'PREDICTIONS.tsv').write_text('name\tprediction\n'+''.join(n+'\t'+s+'\n' for n,s in predictions))
