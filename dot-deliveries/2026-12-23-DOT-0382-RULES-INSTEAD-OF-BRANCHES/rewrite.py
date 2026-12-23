import copy,json,pathlib
P=pathlib.Path(__file__).parent;Q=P.parent
D=Q/'inputs/dot-deliveries'
def folder(n):return next(D.glob('*DOT-'+n+'-*'))
def load(p):return json.loads(p.read_bytes())
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
def children(n):
 k=n[0]
 if k in ('local','literal'):return []
 if k in ('tuple','prim','call'):return n[-1]
 if k in ('length','get','let'):return n[1:]
 if k=='case':return [n[3]]
 if k=='case_of':return [n[1]]+[s for _,s in n[3]]+([n[4]] if n[4]!=None else [])
 raise ValueError(n)
def subtree(s,root):
 seen={}
 def f(k):
  if k in seen:return
  seen[k]=copy.deepcopy(s[k])
  for c in children(s[k]):f(c)
 f(root);return seen
def rename(s,old,new,m):
 for n in s.values():
  if n[0]=='local':
   x=n[1];n[1]=m.get(x,new+x[len(old):] if x.startswith(old+'.') else x)
 return s
def dispatch(d,name,newname,direct,pool):
 s=d['sites'];root=d['root'];op,sub,ch,arms,other=s[root];assert op=='case_of' and other is None
 ps=d['parameters'];disp=s[sub][1].split('.')[-1] if direct else None
 assert not direct or s[sub]==['local',name+'.'+disp]
 params=ps if direct else ['subject']+ps
 sites={};rules=[]
 for i,(ord,body) in enumerate(arms):
  pat=[];m={name+'.'+root+'.b'+str(i):newname+'.r'+str(i)+'.payload'}
  for parm in params:
   if parm==(disp if direct else 'subject'):pat.append(['con',ch,ord,[['var','payload']]])
   else:
    pat.append(['var',parm]);m[name+'.'+parm]=newname+'.r'+str(i)+'.'+parm
  ss=subtree(s,body)
  if direct:assert all(n!=['local',name+'.'+disp] for n in ss.values())
  sites.update(rename(ss,name,newname,m));rules.append({'patterns':pat,'body':body})
 # catchall: all mapped tags already matched; one dead branch plus no else gives structural none, same as original.
 i=len(rules); key=disp if direct else 'subject'
 sites.update({'fallbackRoot':['case_of','fallbackRead',ch,[[arms[0][0],'fallbackDead']],'fallbackElse'],
               'fallbackRead':['local',newname+'.r'+str(i)+'.'+key],
               'fallbackDead':['literal',next(iter(pool))],'fallbackElse':['literal',next(iter(pool))]})
 rules.append({'patterns':[['var',p] for p in params],'body':'fallbackRoot'})
 return {'parameters':params,'sites':sites,'rules':rules}
names=['frac_magpack','frac_z_add','frac_z_cmp','frac_z_main','frac_z_mul','frac_z_neg','frac_z_size','frac_z_sub']
def lib_new(x):
 y=copy.deepcopy(x);defs=y['program']['definitions']
 for n in names:
  d=defs[n]; t=dispatch(d,n,n,True,y['pool'])
  if n==y['program']['entry']:
   h=n+'Rules';defs[h]=dispatch(d,n,h,True,y['pool']);defs[n]={'parameters':d['parameters'],'root':'forward','sites':{'forward':['call',h,['read']], 'read':['local',n+'.'+d['parameters'][0]]}}
  else:defs[n]=t
 return y
def checker_new(x):
 y=copy.deepcopy(x);p=y['program'];name=p['entry'];d=p['definitions'][name];newname=name+'Rules';s=d['sites'];op,sub,ch,arms,other=s[d['root']]
 p['definitions'][newname]=dispatch(d,name,newname,False,y['pool'])
 ss=subtree(s,sub); args=[sub]
 for i,k in enumerate(d['parameters']):
  id='ruleArg'+str(i);ss[id]=['local',name+'.'+k];args.append(id)
 ss['dispatchCall']=['call',newname,args]
 p['definitions'][name]={'parameters':d['parameters'],'root':'dispatchCall','sites':ss}
 return y
if __name__=='__main__':
 a=load(folder('0361')/'LIBRARY.json');save(P/'LIBRARY-RULES.json',lib_new(a))
 for k in ['prime','pell','shortest']:
  a=load(folder('0371')/'templates'/f'{k}.json');save(P/(k+'-RULES.json'),checker_new(a))
