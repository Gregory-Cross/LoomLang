import pathlib,json,hashlib
d=pathlib.Path(__file__).parent
out=d/'starts';out.mkdir(exist_ok=True)
rows=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bits(n):return max(1,n.bit_length())
def mk(name,x,y,left,right):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
 w=a+b+3*(m+1)+4*p;c=bits(x+y)
 events=[('entry',1,0),('a',1,0),('b',1,0),('r',w,c)]
 cases=[('large',100,20,None),('exact',w+3,c,None),('short-work',w+2,c,None),('short-construction',w+3,c-1,None),('both-short',w+2,c-1,None),('zero-work',0,20,None),('entry-only',1,20,None),('first-only',2,20,None)]
 for label,site,bound in [('root-before','r','before-quote'),('root-hold','r','hold'),('root-commit','r','commit'),('left-before','a','before-quote'),('entry-commit','entry','commit'),('unreached','r','commit')]:
  cases.append((label,100,20,{'selection':['d',site,2 if label=='unreached' else 1],'after':bound,'cause':'test interruption'}))
 for label,W,C,sched in cases:
  doc={'batch':'0619','start':name+'-'+label,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':sched or 'no-external-interruption','scope':'serial-root'},'pool':{'x':5,**({'k':2} if 'literal' in (left[0],right[0]) else {})},'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'grant':{'W':W,'C':C},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'a':left,'b':right,'r':['prim','add',['a','b']]}}}},'selection':['d','r',1]}
  paid=[0,0];end=None;rootdebit=[0,0];avail=None;count=0
  for site,wi,ci in events:
   selected=sched and sched['selection']==['d',site,1]
   if selected and sched['after']=='before-quote':end={'stop':{'cause':'test interruption'}};break
   if paid[0]+wi>W:end={'stop':{'axis':'work'}};break
   if paid[1]+ci>C:end={'stop':{'axis':'construction'}};break
   if selected and sched['after']=='hold':end={'stop':{'cause':'test interruption'}};break
   paid=[paid[0]+wi,paid[1]+ci];count+=1
   if site=='r':rootdebit=[wi,ci];avail=[W-paid[0],C-paid[1]]
   if selected and sched['after']=='commit':end={'stop':{'cause':'test interruption'}};break
  if end is None:end={'result':x+y}
  if avail is None:avail=[W-paid[0],C-paid[1]]
  path=out/(doc['start']+'.json');path.write_text(json.dumps(doc,separators=(',',':'))+'\n')
  rows.append(dict(name=doc['start'],sha256=sha(path),result=end,paid=paid,count=count,available=avail,selected_debit=rootdebit))
mk('x-plus-2',5,2,['local','d.p'],['literal','k'])
mk('2-plus-x',2,5,['literal','k'],['local','d.p'])
mk('x-plus-x',5,5,['local','d.p'],['local','d.p'])
(d/'FORECAST.json').write_text(json.dumps(rows,indent=2)+'\n')
print(len(rows))
