"""Merge bound F graphs without altering any definition bodies except resolved name alpha-renaming."""
import json,pathlib,sys,copy,hashlib
INT_PUBLIC='fromnat neg add sub cmp mul div size check'.split()
FRAC_OLD='q_fromint q_read q_neg q_add q_sub q_mul q_cmp q_inv q_div q_gcdpublic q_harmeach q_harmfinal q_checkadd q_checkmul q_solve'.split()
def calls(d):return {s[1] for s in d['sites'].values() if s[0]=='call'}
def closure(defs,wanted):
 todo=set(wanted);seen=set()
 while todo:
  k=min(todo);todo.remove(k)
  if k in seen:continue
  if k not in defs:raise ValueError('unknown definition '+k)
  seen.add(k);todo|=calls(defs[k])-seen
 return seen
def remap(k,d,mp):
 x=copy.deepcopy(d)
 for s in x['sites'].values():
  if s[0]=='call':s[1]=mp[s[1]]
  elif s[0]=='local':
   prefix,rest=s[1].split('.',1)
   if prefix!=k:raise ValueError('foreign binder '+s[1])
   s[1]=mp[k]+'.'+rest
 return x
def integrate(i,f):
 A=i['program']['definitions'];B=f['program']['definitions'];assert i['pool']==f['pool']
 kept=closure(B,set(FRAC_OLD)|{'main'})
 common={k for k in A.keys()&B.keys()&kept if A[k]==B[k]}
 while True:
  n={k for k in common if calls(B[k])<=common}
  if n==common:break
  common=n
 mp={k:k if k in common else 'frac_'+(k[2:] if k.startswith('q_') else 'z_'+k) for k in kept}
 # Cross-name alpha-identical private order test. Verify exact remapped body, no calls.
 assert not calls(B['q_order_eq']) and remap('q_order_eq',B['q_order_eq'],{'q_order_eq':'z_order_eq'})==A['z_order_eq']
 mp['q_order_eq']='z_order_eq'
 assert len(set(mp.values()))==len(mp)
 merged=copy.deepcopy(A)
 for k in sorted(kept):
  if k in common or k=='q_order_eq':continue
  assert mp[k] not in merged;merged[mp[k]]=remap(k,B[k],mp)
 dc=dict(i['declarations'])
 for k,c in f['declarations']:
  if k=='zsign':continue
  if k in dc:assert dc[k]==c
  dc[k]=c
 return dict(program={'entry':'main','definitions':dict(sorted(merged.items()))},declarations=sorted([k,v] for k,v in dc.items()),pool=i['pool'],builtin_pool=i['builtin_pool']),dict(shared=sorted(common|{'z_order_eq'}),removed=sorted(set(B)-kept),fraction_map=mp,public=INT_PUBLIC+[mp[k] for k in FRAC_OLD])
def extract(doc,wanted,entry):
 defs=doc['program']['definitions'];selected=closure(defs,wanted)
 if entry not in selected:raise ValueError('entry must be selected')
 # Preserve only literal roots named by retained graph; follow pool edges recursively.
 labels=set();choices=set()
 def pat(p):
  if p[0]=='con':choices.add(p[1]);[pat(z) for z in p[3]]
 for k in selected:
  a=defs[k]
  for s in a['sites'].values():
   if s[0]=='literal':labels.add(s[1])
   if s[0]=='case':choices.add(s[1])
   if s[0]=='case_of':choices.add(s[2])
  for r in a.get('rules',[]):
   for p in r['patterns']:pat(p)
 # Keep public carrier declarations if relevant to the retained operation entry. These can appear in input/output but not explicit syntax in a shared helper.
 if any(k in INT_PUBLIC for k in selected):choices.add('zrow')
 if any(k.startswith('frac_') for k in selected):choices.update(('zrow','qout'))
 labels.update(doc.get('builtin_pool',[]))
 while True:
  n=set(labels)
  for k in labels:
   v=doc['pool'][k]
   if type(v)==list and v[0]=='tuple':n.update(v[1])
   if type(v)==list and v[0]=='case':choices.add(v[1]);n.add(v[4])
  if n==labels:break
  labels=n
 # Retain empty pool for input serialization and builtin root convention; it is already referenced by operations that need it.
 return dict(program={'entry':entry,'definitions':{k:copy.deepcopy(defs[k]) for k in sorted(selected)}},declarations=sorted([k,v] for k,v in doc['declarations'] if k in choices),pool={k:copy.deepcopy(doc['pool'][k]) for k in sorted(labels)},builtin_pool=[k for k in doc.get('builtin_pool',[]) if k in labels])
def encode(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
if __name__=='__main__':
 q=pathlib.Path(sys.argv[1]);d=q/'delivery';p=next((q/'inputs').rglob('2026-12-23-DOT-0332-INTEGERS-AND-FRACTIONS-CORRECTED'))
 i=json.loads((p/'integer-F.json').read_text());f=json.loads((p/'fraction-F.json').read_text())
 doc,mp=integrate(i,f);(d/'LIBRARY.json').write_bytes(encode(doc));(d/'NAMES.json').write_text(json.dumps(mp,indent=2)+'\n')
 print('merged',len(doc['program']['definitions']),'shared',mp['shared'],'removed',mp['removed'])
 for wanted in (mp['public'],['mul','frac_add'],['frac_solve','size']):
  a=extract(doc,wanted,wanted[0]);b=extract(doc,list(reversed(wanted)),wanted[0]);assert encode(a)==encode(b)
  assert set(a['program']['definitions'])==closure(doc['program']['definitions'],wanted)
  print(wanted[0],len(a['program']['definitions']),hashlib.sha256(encode(a)).hexdigest())
