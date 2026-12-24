import json,pathlib
def start(k,ed):
 profile='a3b-pair' if ed==3 else 'a4-pair'
 pool={'x':3,'y':2,'zero':0,'one':1,'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
 d=dict(batch='text-census',start=f'{ed}-{k}',context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile=profile),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h':'x'},offered=['h'],grant={'W':10000,'C':1000},declarations=[],selection=['d','entry',1],builtin_pool=['empty','none'])
 def fn(p,s,r):return dict(parameters=p,sites=s,root=r)
 if k=='A':
  s={'x':['local','d.p'],'y':['literal','y'],'z':['literal','zero'],'pair':['tuple',['x','y']],'get':['get','pair','z'],'l':['local','d.root'],'ln':['length','l']}
  ops=['add','sub','compare']+(['mul','divmod','shl','shr','and','or','xor'] if ed==4 else [])
  for op in ops:s[op]=['prim',op,['x','y']]
  s['body']=['tuple',[*ops,'ln','get']];s['root']=['let','pair','body']
  defs={'d':fn(['p'],s,'root')}
 elif k=='B':
  s={'x':['local','d.p'],'y':['literal','y'],'subject':['case','option',1,'x'],'a':['local','d.root.b0'],'b':['local','d.root.b1'],'bb':['tuple',['b','y','y']],'other':['literal','zero'],'root':['case_of','subject','option',[[0,'a'],[1,'bb']],'other']}
  defs={'d':fn(['p'],s,'root')}
 elif k=='C':
  s={'x':['local','d.p'],'y':['literal','y'],'root':['call','g',['x','y']]}
  g={'a':['local','g.r0.a'],'b':['local','g.r0.b'],'first':['tuple',['a','b']],'c':['local','g.r1.c'],'e':['local','g.r1.e'],'second':['tuple',['c','e']]}
  gg=dict(parameters=['p','q'],sites=g,rules=[dict(patterns=[['con','option',1,[['var','a']]],['var','b']],body='first'),dict(patterns=[['var','c'],['var','e']],body='second')])
  h=fn(['p'],{'a':['local','h.p'],'root':['call','d',['a']]},'root')
  defs={'d':fn(['p'],s,'root'),'g':gg,'h':h}
 elif k=='D':
  defs={'d':fn(['p'],{'a':['local','d.p'],'r':['call','g',['a']]},'r'),
  'g':fn(['p'],{'x':['local','g.p'],'z':['literal','zero'],'one':['literal','one'],'cmp':['prim','compare',['x','z']],'dec':['prim','sub',['x','one']],'again':['call','g',['dec']],'out':['local','g.p'],'low':['literal','zero'],'r':['case_of','cmp','order',[[0,'low'],[1,'out'],[2,'again']],None]},'r')}
 else:
  defs={'d':fn(['p'],{'a':['local','d.p'],'r':['call','g',['a']]},'r'),
  'g':fn(['p'],{'a':['local','g.p'],'r':['call','h',['a']]},'r'),
  'h':fn(['p'],{'r':['local','h.p']},'r'),
  'u':fn(['p'],{'r':['literal','one']},'r')}
 def unshare(df):
  if 'root' not in df:return
  old=df['sites'];out={};seen={};seq=[0]
  def visit(site,parent):
   key=(site,parent)
   if key in seen:return seen[key]
   n=site if site not in out else site+'_copy'+str(seq[0]);seq[0]+=1;seen[key]=n
   a=list(old[site]);out[n]=a
   if a[0] in ('prim','call'):a[2]=[visit(v,n)for v in a[2]]
   elif a[0]=='tuple':a[1]=[visit(v,n)for v in a[1]]
   elif a[0]=='case':a[3]=visit(a[3],n)
   elif a[0]=='case_of':
    a[1]=visit(a[1],n);a[3]=[[k,visit(v,n)]for k,v in a[3]]
    if a[4] is not None:a[4]=visit(a[4],n)
   elif a[0] in ('let','get','length'):a[1:]=[visit(v,n)for v in a[1:]]
   return n
  visit(df['root'],None);df['sites']=out
 for df in defs.values():unshare(df)
 d['program']=dict(entry='d',definitions=defs)
 return d
if __name__=='__main__':
 print(json.dumps([start(k,ed)for ed in (3,4) for k in 'ABCDE'],ensure_ascii=False,indent=2))
