import json,copy
base=json.load(open('starts.json'))
out=[]
def clone(idx,name):
 x=copy.deepcopy(base[idx-1]); x['id']=name; out.append(x); return x['document']
for mode in 'ABCD':
 d=clone(1,mode); d['pool']['one']=1; s={'start':['literal','one'],'zero':['literal','zero']}; prev='start'
 for i in range(40):
  k='step'+str(i); t='tuple'+str(i)
  if mode=='A':s[k]=['prim','sub',[prev,'zero']]
  else:
   s[t]=['tuple',[prev]]
   if mode=='B':s[k]=['get',t,'zero']
   elif mode=='C':s[k]=['length',t]
   else:k=t
  prev=k
 d['program']['definitions']['main'].update(sites=s,root=prev)
for name,grant in [('E',dict(L=6)),('F',dict(L=6,W=31)),('G',dict(L=6,C=2))]:
 d=clone(7,name);d['grant'].update(grant)
for name,pattern,body in [('H',['var','x'],['local','id.r0.x']),('I',['con','option',1,[]],['literal','two'])]:
 d=clone(20,name);d['program']['definitions']['id']=dict(parameters=['x'],sites={'b':body},rules=[dict(patterns=[pattern],body='b')])
d=clone(18,'J');d['program']['definitions']['main']['sites']['r']=['tuple',['a','a']]
d=clone(2,'K');d['pool']['two']=2**4096;d['grant'].update(C=0,L=3)
json.dump(out,open('extra_starts.json','w'),indent=1)
