import json,copy
from check_names import compare,Different
def doc(name,params,root,sites,decl=()):
 return {'program':{'entry':name,'definitions':{name:{'parameters':params,'root':root,'sites':sites}}},'declarations':list(decl),'builtin_pool':[],'pool':{'two':2,'three':3}}
A=doc('main',['x'],'sum',{'sum':['prim','add',['left','right']],'left':['local','main.x'],'right':['literal','two']})
B=doc('other',['y'],'total',{'total':['prim','add',['a','b']],'a':['local','other.y'],'b':['literal','two']})
C=doc('m',['x'],'out',{'out':['let','init','use'],'init':['literal','three'],'use':['local','m.out']})
D=doc('f',['z'],'p',{'p':['let','q','r'],'q':['literal','three'],'r':['local','f.p']})
E=doc('m',['x'],'out',{'out':['case_of','subject','order',[[1,'arm']], 'rest'],'subject':['prim','compare',['a','b']],'a':['local','m.x'],'b':['literal','two'],'arm':['local','m.out.b0'],'rest':['literal','three']})
F=doc('f',['z'],'p',{'p':['case_of','q','order',[[1,'r']], 's'],'q':['prim','compare',['t','u']],'t':['local','f.z'],'u':['literal','two'],'r':['local','f.p.b0'],'s':['literal','three']})
G=doc('m',['x'],'out',{'out':['call','aux',['a']],'a':['local','m.x']});G['program']['definitions']['aux']={'parameters':['z'],'root':'v','sites':{'v':['local','aux.z']}}
H=doc('f',['w'],'p',{'p':['call','helper',['q']],'q':['local','f.w']});H['program']['definitions']['helper']={'parameters':['v'],'root':'r','sites':{'r':['local','helper.v']}}
I=doc('m',['x'],'out',{'out':['tuple',['a','a']],'a':['local','m.x']})
J=doc('f',['y'],'p',{'p':['tuple',['q','q']],'q':['local','f.y']})
neg=[]
def edit(base,field,val):
 x=copy.deepcopy(base)
 d=x['program']['definitions'][x['program']['entry']]['sites'];d[field]=val;return x
neg=[('operation',A,edit(B,'total',['prim','sub',['a','b']])),('capture',C,edit(D,'r',['local','f.z'])),('tag',E,edit(F,'p',['case_of','q','order',[[2,'r']],'s'])),('call',G,edit(H,'p',['call','f',['q']])),('value',A,edit(B,'b',['literal','three']))]
pairs=[(True,'arithmetic',A,B),(True,'let',C,D),(True,'case',E,F),(True,'call',G,H),(True,'shared occurrence',I,J)]+[(False,*x) for x in neg]
if __name__=='__main__':
 for expected,name,a,b in pairs:
  try:r={'same':True,'map':compare(a,b)}
  except Different as err:r={'same':False,'reason':str(err)}
  assert r['same']==expected,(name,r)
  print(json.dumps({'name':name,'expected':expected,**r}))
