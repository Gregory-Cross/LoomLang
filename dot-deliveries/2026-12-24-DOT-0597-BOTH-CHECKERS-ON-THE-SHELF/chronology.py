"""Independent abstract successful action order, plan data only.
Branch representation is an ordered family of symbolic subpaths.
Not a dynamic paid event schedule or failed-helper model."""
from source_plan import build
from rule_reader import check
from provenance_controls_stub import doc_ordered
def order(m,i):
 r=m['rows'][i];op=r['op'];ch=r['children']
 if op=='LET':
  return [('enter',i)]+order(m,ch[0])+[('bind',i)]+order(m,ch[1])+[('leave',i)]
 if op=='ANALYSIS':
  return [('enter',i)]+order(m,ch[0])+[('select',i)]+[('alternatives',tuple(tuple(order(m,j)) for j in ch[1:]))]
 if op=='RULES':
  return [('match',i),('alternatives',tuple(tuple(order(m,j)) for j in ch))]
 return ([('open',i)] if op=='CALL' else [])+sum((order(m,j) for j in ch),[])+[('obtain',i)]
def verify(doc,proposed):
 m=build(doc);check(proposed==order(m,m['roots'][m['entry']]),'source-derived chronological order')
if __name__=='__main__':
 import json
 doc=doc_ordered();m=build(doc);a=order(m,m['roots'][m['entry']]);verify(doc,a);b=a[:];b[0],b[1]=b[1],b[0]
 assert a!=b
 try:verify(doc,b);refused=False
 except Exception:refused=True
 print(json.dumps({'healthy':True,'reversed_obtains_refused':refused,'same_consumer':a[-1]==b[-1]}))
