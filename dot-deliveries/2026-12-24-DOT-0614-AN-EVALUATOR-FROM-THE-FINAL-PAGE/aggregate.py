"""Create bounded public ledger from private digest-only ledgers, no private events."""
import collections,hashlib,json,sys
from pathlib import Path
w=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
def load(p):
 return {(r['name'],r['observer']):r for r in map(json.loads,p.read_text().splitlines())}
def mechanism(name,r,b):
 if r['class']=='report':return 'pre-entry report omitted: E3-d/E4-d/MEMBERS'
 if r['class']=='refusal' and b['class']!='refusal':return 'incomplete admission validator: E4-a/E3-d/E4-d'
 if name.startswith('far-shl'):return 'independent implementation width cap: E4-e'
 if name=='utf8-edges':return 'Unicode scalar decoder library rejects noncharacters: E4-a Text and INPUT'
 if r['class']=='result' and b['class']=='refusal':return 'large decimal reader numeric precision (source candidate): E4-a Text/natural'
 if (r['class']!=b['class'] or r['paid']!=b['paid']) and ('analysis' in name or 'bare-none' in name or name in ('shows-screen-initializer','cut-at-a-second-visit','second-visits-in-a-callee')):return 'analysis else/nonmatching subject slip: E3-c'
 if r['class']!=b['class']:return 'class discrepancy not yet localized'
 if r.get('answer')!=b.get('answer') or r.get('paid')!=b.get('paid') or ('projection_sha'in r and r.get('projection_sha')!=b.get('projection_sha')):return 'semantic discrepancy not yet localized'
 return ''
def ledger(panel,r,b,proj):
 # public hashes and final paid balances, no private event rows.
 counts=collections.Counter();causes=collections.Counter(); rows=[]; differs=[]
 for key,x in sorted(r.items(),key=lambda item:(item[1]['i'],item[0][1]=='linked-exact')):
  y=b.get(key);z=proj.get(key,x); name,obs=key
  if y is None:
   counts['not_run']+=1;continue
  assert y['start_sha']==x['start_sha']==z['start_sha']
  if proj.get(key):assert x['sha256']==z['sha256'] and x['exit']==z['exit']
  counts['offered']+=1;counts['reference_'+x['class']]+=1;counts['blind_'+y['class']]+=1
  refu=x['class']==y['class']=='refusal'; logical=x['class']==y['class'] and x['class'] in ('result','stop','failure')
  ans=logical and x['answer']==y['answer'];paid=logical and x['paid']==y['paid']
  projmatch=logical and z.get('projection_sha') is not None and z['projection_sha']==y.get('projection_sha')
  pub=logical and z.get('public_sha') is not None and z['public_sha']==y.get('public_sha')
  full=(x['exit'],x['sha256'],x['bytes'])==(y['exit'],y['sha256'],y['bytes']) and (x['exit']!=2 or refu) and not(x['limit'] or y['limit'])
  for n,v in [('refusals_match',refu),('comparable_logical',logical),('answer_match',ans),('paid_match',paid),('projection_measured',logical and z.get('projection_sha') is not None),('projection_match',projmatch),('public_measured',logical and z.get('public_sha') is not None),('public_match',pub),('joint_logical',ans and paid),('joint_public',ans and paid and pub),('exact_wire_or_refusal',full)]:
   counts[n]+=int(bool(v))
  why='' if refu or ans and paid and (z.get('public_sha') is None or pub) else mechanism(name,x,y)
  if why:causes[why]+=1;differs.append((name,obs,x['class'],y['class'],why))
  # Only public ending class, total paid, final observer comparison flags; record content never emitted.
  row=[name,obs,x['start_sha'],x['exit'],x['bytes'],x['sha256'],y['exit'],y['bytes'],y['sha256'],x['class'],y['class'],json.dumps(x['paid'],separators=(',',':')),json.dumps(y['paid'],separators=(',',':')),int(ans),int(paid),int(projmatch) if z.get('projection_sha') else '-',int(pub) if z.get('public_sha') else '-',int(refu),int(full),why]
  rows.append('\t'.join(map(str,row))+'\n')
 hdr='name\tobserver\tstart_sha\tref_exit\tref_bytes\tref_sha\tblind_exit\tblind_bytes\tblind_sha\tref_ending\tblind_ending\tref_total_paid\tblind_total_paid\tanswer_match\tpaid_match\tprojection_match\tpublic_envelope_match\trefusal_match\texact_wire_or_refusal\tdisposition\n'
 j=0;s=hdr
 for row in rows:
  if len((s+row).encode())>70000:
   (out/f'{panel}-{j:02}.tsv').write_text(s);j+=1;s=hdr
  s+=row
 if s!=hdr:(out/f'{panel}-{j:02}.tsv').write_text(s)
 return {'counts':dict(counts),'difference_categories':dict(causes),'reference_total':len(r),'blind_total':len(b),'projection_reference_total':len(proj),'difference_offers':len(differs)}
rset=load(w/'ref-set-public.jsonl');bset=load(w/'blind-set.jsonl');raced=load(w/'ref-draw.jsonl');bdraw=load(w/'blind-draw.jsonl');pdraw=load(w/'ref-draw-public.jsonl')
summary={'set':ledger('set',rset,bset,rset),'draw':ledger('draw',raced,bdraw,pdraw)}
(out/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
