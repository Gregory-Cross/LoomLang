import pathlib,json,copy
p=pathlib.Path(__file__).resolve().parent
g={'batch':'reader0404','start':'GOOD','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'five':5,'two':2},'admissions':{'input':'five'},'offered':['input'],'grant':{'W':100,'C':100},'declarations':[],'program':{'entry':'main','definitions':{'main':{'parameters':['p'],'root':'callf','sites':{'callf':['call','f',['arg']],'arg':['local','main.p']}},'f':{'parameters':['x'],'root':'sum','sites':{'sum':['prim','add',['left','right']],'left':['local','f.x'],'right':['literal','two']}}}},'selection':['main','callf',1],'builtin_pool':[]}
def put(d,n):
 d['start']=n;(p/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
put(copy.deepcopy(g),'GOOD')
d=copy.deepcopy(g);d['context']['descriptors']['profile']='a3b-pari';put(d,'PROFILE')
d=copy.deepcopy(g);d['program']['definitions']['f']['sites']['left']=['local','x'];put(d,'LOCAL')
d=copy.deepcopy(g);d['pool']['second']=2;put(d,'DUPPOOL')
d=copy.deepcopy(g);d['program']['definitions']['f']['sites']['sum']=['prim','add','left','right'];put(d,'PRIMSHAPE')
d=copy.deepcopy(g);d['program']['definitions']['main']['sites']['extra']=['literal','two'];d['program']['definitions']['main']['sites']['callf']=['call','f',['arg','extra']];put(d,'ARITY')
