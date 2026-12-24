"""Additional finite semantic-order controls; no native execution or compilation."""
import pathlib,sys,json,hashlib,importlib.util,re
q=pathlib.Path(sys.argv[1]).resolve();sys.path[:0]=[str(q/'delivery/checker'),str(q/'tree/compiler/m2/machine'),str(q/'delivery')]
import checker,a1_emit,cutter
spec=importlib.util.spec_from_file_location('ep',q/'delivery/extra-panel.py');ep=importlib.util.module_from_spec(spec);spec.loader.exec_module(ep)
def controls(c,m):
 words,_=cutter.cut(c);v=[w.value.decode() for w in words];lines={}
 for i,w in enumerate(words):lines.setdefault(w.line,[]).append(i)
 found=set()
 def change(items):
  raw=c
  for i,s in sorted(items,reverse=True):
   w=words[i];raw=raw[:w.at]+s.encode()+raw[w.at+len(w.value):]
  return raw
 for ii in lines.values():
  t=[v[i] for i in ii]
  sym=t[3] if len(t)>3 and t[:3]==['static','const','size_t'] else ''
  family='args-order' if sym.startswith('args_') else sym+'-order' if sym in ('written','ruled') else None
  if family and family not in found:
   k=t.index('{');ns=[i for i in ii[k+1:] if v[i].isdigit() and int(v[i])>0]
   if len(ns)>1 and v[ns[0]]!=v[ns[1]]:
    found.add(family);yield family,change([(ns[0],v[ns[1]]),(ns[1],v[ns[0]])])
  if sym=='first' and 'first-representative' not in found:
   k=t.index('{');ns=[i for i in ii[k+1:] if v[i].isdigit()]
   for j,i in enumerate(ns):
    if int(v[i])<j:
     found.add('first-representative');yield 'first-representative',change([(i,str(j))]);break
  if len(t)>3 and t[:3]==['static','const','arm'] and 'analysis-tag' not in found:
   k=t.index('{');ns=[i for i in ii[k+1:] if v[i].isdigit()]
   if ns:
    i=ns[0];found.add('analysis-tag');yield 'analysis-tag',change([(i,str((int(v[i])+1)%2))]) if int(v[i])<2 else change([(i,'0')])
  if t[:3]==['if','(','call'] or t[:4]==['else','if','(','call']:
   for i in ii:
    if v[i].startswith('definition_') and 'driver-target' not in found:
     f=int(v[i].split('_')[-1]);n=m['ids'][f]
     alt=next((k for k,s in m['ids'].items() if k!=f and m['params'][s]==m['params'][n] and 'definition_'+str(k) in m['bodies']),None)
     if alt is not None:
      found.add('driver-target');yield 'driver-target',change([(i,'definition_'+str(alt))])
  for i in ii:
   if v[i]=='a1_hand' and 'hand-form' not in found:
    found.add('hand-form');yield 'hand-form',change([(i,'a1_hand_label')])
if __name__=='__main__':
 for n,d in ep.docs():
  raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode();c,_=a1_emit.emit(raw,'production');m,why=checker.relation(c,d)
  if m is None:continue
  for k,x in controls(c,m):
   if x==c:continue
   y,why=checker.relation(x,d)
   print(json.dumps(dict(name=n,kind=k,expect=False,yes=y is not None,sha=hashlib.sha256(x).hexdigest(),reason=why)),flush=True)
