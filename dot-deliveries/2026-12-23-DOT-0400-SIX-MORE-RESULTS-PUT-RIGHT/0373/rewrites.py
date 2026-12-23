"""Only replace proved private arithmetic helpers within existing domain."""
import copy
def simple(name,params,op):
 return {'parameters':params,'root':'r','sites':{'r':['prim',op,['x','y']],'x':['local',name+'.'+params[0]],'y':['local',name+'.'+params[1]]}}
def remainder(name,params,zero='one'):
 d=simple(name,params,'divmod');d['sites']['dv']=d['sites'].pop('r');d['sites']['r']=['get','dv','i'];d['sites']['i']=['literal',zero];return d
def ladder(name,params):
 # let v=divmod(n,step) in tuple(mul(get(v,0),w),get(v,1)).
 # private step>0; all old guards retained. Distinct operand occurrence names.
 a,b,w=params
 return {'parameters':params,'root':'bind','sites':{
 'bind':['let','dv','pair'],'dv':['prim','divmod',['n','d']],'n':['local',name+'.'+a],'d':['local',name+'.'+b],
 'pair':['tuple',['weighted','rem']],'weighted':['prim','mul',['q','w']],'q':['get','qr','i0'],'qr':['local',name+'.bind'],'i0':['literal','zero'],'w':['local',name+'.'+w],
 'rem':['get','rr','i1'],'rr':['local',name+'.bind'],'i1':['literal','one']}}
def modular(name,params):
 a,b,n=params
 return {'parameters':params,'root':'r','sites':{'r':['get','d','one'],'one':['literal','one'],'d':['prim','divmod',['m','n']],'n':['local',name+'.'+n],'m':['prim','mul',['x','y']],'x':['local',name+'.'+a],'y':['local',name+'.'+b]}}
def rewrite(doc,kind):
 x=copy.deepcopy(doc);defs=x['program']['definitions'];changed={}
 def put(n,fn):
  if n in defs:
   old=defs[n];defs[n]=fn(n,old['parameters']);changed[n]=[len(old['sites']),len(defs[n]['sites'])]
 if kind=='pell':put('mul',lambda n,p:simple(n,p,'mul'))
 elif kind=='prime':
  put('mul',lambda n,p:simple(n,p,'mul'));put('mmul',modular)
 else:
  put('nmul',lambda n,p:simple(n,p,'mul'));put('ladder',ladder)
  for n in ('frac_rem','q_rem'):put(n,remainder)
 return x,changed
