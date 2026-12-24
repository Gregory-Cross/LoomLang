import json,sys
from panel import graph,packed,D
from model import metered
def freeze():
 cases=[]
 def add(f,name,x,code):
  result,price,events=metered(json.loads((D/(f+'.json')).read_text()),x)
  assert result==code
  cases.append(dict(name=name,format=f,data=x,expected=code,price=price,events=events))
 for f in ('plain','packed'):
  x=graph(4,4);x=packed(x) if f=='packed' else x;add(f,'K4',x,1)
  x=graph(3,3);x=packed(x) if f=='packed' else x
  if f=='packed':x[2][0]=8
  else:x[2][0][0]=2
  add(f,'row-range',x,3)
  x=graph(3,3);x=packed(x) if f=='packed' else x;x[3][0]=[];add(f,'wrong-colour-kind',x,2)
  x=graph(3,3);x=packed(x) if f=='packed' else x;x[4][0]=[];add(f,'wrong-clique-kind',x,2)
 return {'records':cases}
if __name__=='__main__':print(json.dumps(freeze(),separators=(',',':')))
