import sys,json
import measure as M
sys.path.insert(0,str(M.Q/'delivery'))
import bound as B
def late():
 good={B.size(v) for k,i,v,g in M.panel() if k=='08' and i.startswith('fresh') and int(i[6:])%3==0}
 for n in range(4,64):
  if len(M.factor(n))==1 and M.factor(n)==[(n,1)]:continue
  fs=M.factor(n-1)
  g=next((g for g in range(n-1,1,-1) if pow(g,n-1,n)!=1 and all(pow(g,(n-1)//q,n)!=1 for q,k in fs)),None)
  if g is None:continue
  p={'g':g,'factors':[{'q':q,'k':k,'t':(n-1)//q,'proof':M.cert(q)} for q,k in fs]}
  v=M.adapt08({'question':{'n':n},'evidence':{'proof':p}})
  if B.size(v) in good:yield str(n),v
if __name__=='__main__':
 p=M.construct08()
 for i,v in list(late())[:25]:
  for o in ['ordinary','linked-exact']:
   a=M.run(p,'08','late-'+i,4,v,{'W':10000000,'C':10000000},o);a['formula']=B.bound(v);a['size']=B.size(v);print(json.dumps(a),flush=True)
