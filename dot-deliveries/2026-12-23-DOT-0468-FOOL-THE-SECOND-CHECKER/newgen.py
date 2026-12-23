import copy,re,json
def docs(base,written,emit):
 def make(n,defs,v=3,decl=()):
  d=copy.deepcopy(base);d['batch']='DOT468';d['start']=n;d['pool']={'zero':0,'one':1,'five':5,'in':v} if v not in (0,1,5) else {'zero':0,'one':1,'five':5}
  d['admissions']={'h0':{0:'zero',1:'one',5:'five'}.get(v,'in')}; d['context']['descriptors']['profile']='a3b-pair';d['context']['program']='P'+n;d['selection']=['d','entry',1];d['declarations']=[list(x) for x in decl]
  d['program']={'entry':'d','definitions':defs};return d
 def tree(params,root,**sites):return dict(parameters=params,root=root,sites=sites)
 a=tree(['x'],'z',z=['case_of','cmp','order',[[2,'call']], 'zero'],cmp=['prim','compare',['arg','zero1']],arg=['local','d.x'],zero1=['literal','zero'],zero=['literal','zero'],call=['call','d',['minus']],minus=['prim','sub',['arg2','one']],arg2=['local','d.x'],one=['literal','one'])
 defs=[
 make('tail3',{'d':a}),
 make('tail70',{'d':a},70),
 make('ordered',{'d':tree(['p'],'c',c=['call','f',['a','b']],a=['local','d.p'],b=['literal','one']),'f':tree(['x','y'],'z',z=['prim','sub',['l','r']],l=['local','f.x'],r=['local','f.y'])}),
 make('sharelet',{'d':tree(['p'],'l',l=['let','v','z'],v=['prim','add',['arg','one']],arg=['local','d.p'],one=['literal','one'],z=['prim','add',['x','x']],x=['local','d.l'])}),
 make('rulearm',{'d':tree(['p'],'c',c=['call','g',['a']],a=['case','choice',1,'arg'],arg=['local','d.p']),'g':dict(parameters=['x'],rules=[dict(patterns=[['con','choice',0,[['var','a']]]],body='z'),dict(patterns=[['var','b']],body='o')],sites={'z':['literal','zero'],'o':['literal','one']})},3,[('choice',2)])
 ]
 out=[]
 for d in defs:
  try:b=written(d);g,_=emit(b,'production')
  except Exception as e:print('generation-refused',d['start'],str(e));continue
  cs=[]
  m=re.search(rb'frame\[(\d+)\],frame\[(\d+)\]',g)
  if m:cs.append(('pass-swap',g[:m.start()]+b'frame['+m[2]+b'],frame['+m[1]+b']'+g[m.end():]))
  m=re.search(rb'(if\(!a1_step\(r,&f,\d+\)\) goto stop;\n)(if\(!a1_step\(r,&f,\d+\)\) goto stop;\n)',g)
  if m:cs.append(('step-swap',g[:m.start()]+m[2]+m[1]+g[m.end():]))
  for x,y in [(b'"zero",LITERAL',b'"one",LITERAL'),(b'"one",LITERAL',b'"zero",LITERAL'),(b',ADD,',b',SUB,'),(b',SUB,',b',ADD,')]:
   if x in g:cs.append(('row-'+x.decode().replace('"','').replace(',','-'),g.replace(x,y,1)))
  if b'if(b==0) {' in g and b'} else if(b==1) {' in g:cs.append(('dispatch',g.replace(b'if(b==0) {',b'if(b==1) {',1).replace(b'} else if(b==1) {',b'} else if(b==0) {',1)))
  for j,(r,c) in enumerate(cs):out.append(('new-e3',d['start']+'-'+str(j),b,c,g,'linked-exact',r))
 return out
