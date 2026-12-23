from harness import *
from cases import *
import random
def pre_mode():
 for d in prepanel():
  if d['context']['descriptors']['profile']=='a4-pair':yield d
 for i in range(60):
  d=pre("a4-pair",["builtin","duplicate","undeclared","alt"][i%4],100+i)
  d['pool']['input']=10+i
  yield d
def seven(n):
 rng=random.Random(476)
 for i in range(n):
  op=['and','or','xor','shl','shr','mul','divmod'][i%7]
  x=rng.randrange(2,256);y=rng.randrange(3,17) if op in ['shl','shr'] else rng.randrange(0,256)
  d=base(f'seven-{i}');d['pool']={'input':x}
  if y!=x:d['pool']['b']=y
  b='input' if x==y else 'b'
  d['program']['definitions']['d']=dict(parameters=['x'],root='r',sites={'r':['prim',op,['a','b']],'a':['local','d.x'],'b':['literal',b]})
  if i%4==1:
   d['program']['definitions']['d']=dict(parameters=['x'],root='r',sites={'r':['call','f',['a','b']],'a':['local','d.x'],'b':['literal',b]})
   d['program']['definitions']['f']=dict(parameters=['u','v'],root='r',sites={'r':['prim',op,['a','b']],'a':['local','f.u'],'b':['local','f.v']})
  if i%4==2:
   d['program']['definitions']['d']=dict(parameters=['x'],root='l',sites={'l':['let','a','r'],'r':['prim',op,['c','b']],'a':['local','d.x'],'b':['literal',b],'c':['local','d.l']})
  if i%4==3:
   d['program']['definitions']['d']=dict(parameters=['x'],root='r',sites={'r':['call','f',['a','b']],'a':['local','d.x'],'b':['literal',b]})
   d['program']['definitions']['f']=dict(parameters=['u','v'],rules=[dict(patterns=[['var','u'],['var','v']],body='r')],sites={'r':['prim',op,['a','b']],'a':['local','f.u'],'b':['local','f.v']})
  if i%6 in (1,2,3):
   d['context']['schedule']=dict(after=['hold','commit','before-quote'][i%6-1],cause='integration',selection=['d','r',1])
  yield d
def limits():
 for d in [limit('far-shift'),limit('width-guard',8000000),limit('record-bound',1536006),account(),second_visit()]:yield d
if __name__=='__main__':
 mode=sys.argv[1]
 panel=pre_mode() if mode=='pre' else limits() if mode=='limits' else seven(int(sys.argv[2]))
 for d in panel:
  for o in ('ordinary','linked-exact'):
   print(json.dumps(trial(d,o)),flush=True)
