"""Page-derived supplemental starts. NOT claimed minimal or frozen-set survivors."""
import json, copy, pathlib
def bits(a):return max(1,a.bit_length())
def quote(op,a,b):
 x,y=bits(a),bits(b);m=max(x,y);p=bits(2*(x+y+2))
 if op=='add':return (a+b,x+y+3*(m+1)+4*p,bits(a+b))
 if op=='sub':return (max(a-b,0),x+y+x+4*p+2*(m+1),bits(max(a-b,0)))
 raise ValueError(op)
def generate():
 # unary entry p, separate reads, no duplicate catalogue content.
 for op,a,b in [('add',0,1),('add',1,1),('add',2,1),('add',7,1),('sub',1,2),('sub',3,3),('sub',8,1)]:
  result,w,c=quote(op,a,b)
  pool={'a':a};sites={'a':['local','d.p']}
  if a==b:sites['b']=['local','d.p']
  else:pool['b']=b;sites['b']=['literal','b']
  sites['r']=['prim',op,['a','b']]
  yield start(op+str(a)+'-'+str(b),pool,sites,'r'),result,[w+3,c]
 def extra(tag,sites,root,result,pair):
  return start(tag,{'a':2},sites,root),result,pair
 yield extra('alias-tuple',{'a':['local','d.p'],'b':['local','d.p'],'r':['tuple',['a','b']]},'r','⟨2,2⟩',[10,3])
 # s=4, j=2, tuple price7, entry/reads3 =>10.
 yield extra('empty-tuple',{'r':['tuple',[]]},'r','⟨⟩',[2,1])
 yield extra('formed-case',{'a':['local','d.p'],'r':['case','truth',1,'a']},'r','truth.1(2)',[6,2])
def start(name,pool,sites,root):
 return {'batch':'DOT0479','start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':'a'},'offered':['h'],'grant':{'W':1000,'C':1000},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'sites':sites,'root':root}}},'selection':['d','entry',1],'builtin_pool':[]}
if __name__=='__main__':
 for doc,result,pair in generate():print(json.dumps({'start':doc,'expected_public_result':result,'expected_total':pair},ensure_ascii=False,separators=(',',':')))
