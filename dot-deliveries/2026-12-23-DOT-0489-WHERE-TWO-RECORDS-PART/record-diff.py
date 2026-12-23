#!/usr/bin/env python3
"""Diagnostic only. Files are read linewise; never interprets arbitrary code."""
import argparse,json,sys,hashlib,itertools
from pathlib import Path
H=set("""definition occurrence site let_site subject_site analysis_site body visit activation commit_ordinal origin position reference paid_event kind arity choice count alternative access phase contribution index digit sweep batch start observer start_context event source initial balances_before requested deficits settled attempted_debit debit_attempted event_debit latest_debit committed_prefix_before committed_prefix_after committed_pair fragments holds_reached holds_released holds_consumed outstanding held_account request_prefix trail_prefix pending_arguments pending_primitives pending_construction pending_loops primitive terminal axis limiting_scope child completed target contribution_reads binder handle literal bound_by_commit bound_at_prefix initializer_paid_event initializer_origin operands child_sites formals prepayment operand_headers price work_affordable construction_affordable affordable size_pass width_evidence pair unreserved construction digit_reads deficit replaces tuple in_range accesses value debit publication after cause natural_add_price natural_sub_price b8_price wrong_kind_add_price wrong_kind_sub_price left_width right_width m p T R work route a b alpha gamma contributions classification minimum exact_width exact_deficit possible_widths deficit_image symbolic_deficit members lower upper C operands profile price_row expression bindings header slots natural binary_digits width payload_source order_witness result_source obtained_reference method widths first_difference position_check available committed_prefix subject_prefix_before subject_header subject_origin ready_arguments expected observed analysis_visit branch_position subject_reference parameter_position payload_depth rule discarded_bindings argument_reference argument_paid_event argument_origin projection private_projection_accesses failure_argument""".split())
D=set("""report category cause detail phase subject locus program export selection admission_map offered declaration_position catalogue_reference path variable operation profile kind rule position alternative choice count expected observed payload_depth parameter_position definition occurrence reference handle site""".split())
E=set("""transition available committed_prefix choice subject_prefix_before subject_site subject_header subject_origin subject_reference accesses selection stop target phase ready_arguments callee_activation call_commit_ordinal rejected selected failure argument_references held failing_position reason discarded_bindings substitution body binding position committed_pair outstanding_at_stop scheduled_stage selected_debit result later_readable_state public_actions activation grant W C canonical_zero payload arguments choices admitted_input entry meaning_manifest head_coverage possible_effects schedule after admission admission_map build descriptors canonical hash profile export program scope offered terminal commit init subject""".split())
B=set("""requested deficits balances_before initial settled attempted_debit debit_attempted event_debit latest_debit committed_pair construction work price natural_add_price natural_sub_price b8_price wrong_kind_add_price wrong_kind_sub_price width_evidence pair unreserved holds_reached holds_released holds_consumed outstanding contribution_reads operand_headers digit_reads left_width right_width m p R T alpha gamma contributions arity exact_width exact_deficit possible_widths deficit_image symbolic_deficit classification minimum affordable construction_affordable work_affordable replaces size_pass""".split())
C=set("""reference paid_event origin activation visit commit_ordinal binder bound_by_commit bound_at_prefix initializer_paid_event initializer_origin argument_paid_event argument_origin argument_reference subject_origin slots pending_arguments pending_primitives pending_construction pending_loops completed target child child_sites formals position obtained_reference""".split())
def section(row,path):
 key=next((x for x in reversed(path) if isinstance(x,str)),'')
 tags=[]
 if any(k in path[:-1] for k in ('choices','head_coverage')):return 'E3-e (dynamic map key)'
 if row.get('kind')=='pre-entry' or key in D:tags.append('E3-d')
 if key in B:tags.append('E3-b')
 if key in C:tags.append('E3-c')
 if row.get('kind') in ('private-structure','public-projection') or key in E:tags.append('E3-e')
 if key in H:tags.append('E3-h')
 return ', '.join(dict.fromkeys(tags)) or 'UNMAPPED: E3-h/E3-d/E3-e'
def parse(raw):
 if not raw:return None,'EOF'
 if not raw.endswith(b'\n'):return None,'missing LF or cut record'
 def obj(p):
  d={}
  for k,v in p:
   if k in d:raise ValueError('duplicate key')
   d[k]=v
  return d
 try:
  v=json.loads(raw,object_pairs_hook=obj,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('non-JSON constant')))
  if not isinstance(v,dict):return None,'nonobject record'
  return v,None
 except (ValueError,UnicodeError,RecursionError) as e:return None,'malformed JSON: '+str(e)[:100]
def pathdiff(a,b,p=()):
 if type(a)!=type(b):return p,a,b
 if isinstance(a,dict):
  for k in sorted(a.keys()|b.keys(),key=lambda x:x.encode()):
   if k not in a:return p+(k,),'<absent>',b[k]
   if k not in b:return p+(k,),a[k],'<absent>'
   z=pathdiff(a[k],b[k],p+(k,))
   if z:return z
 elif isinstance(a,list):
  for i,(x,y) in enumerate(zip(a,b)):
   z=pathdiff(x,y,p+(i,))
   if z:return z
  if len(a)!=len(b):return p+('length',),len(a),len(b)
 elif a!=b:return p,a,b
 return None
def identity(r):return tuple(r.get(x) for x in ('kind','transition','event','definition','occurrence','visit','activation','committed_prefix_before','committed_prefix'))
def pretty(v):
 s=json.dumps(v,ensure_ascii=False,separators=(',',':'))
 return s if len(s)<=180 else s[:150]+'… (sha256='+hashlib.sha256(s.encode()).hexdigest()[:16]+')'
def price(r):
 event=r.get('event');q=next((x for x in r.get('fragments',[]) if isinstance(x,dict) and x.get('phase')=='Quote'),{})
 headers=q.get('operand_headers',[]);h=[x.get('contribution') for x in headers];w=[x.get('width') for x in headers];req=r.get('requested')
 if event in ('entry','literal','local','call'):return '1+0 = work 1, construction 0'
 if event in ('case','tuple'):
  h=[x.get('contribution') for x in q.get('contribution_reads',[])]
  if all(type(v)==int for v in h) and q:
   j=len(h);return f'{sum(h)}+{j}+1={sum(h)+j+1}, construction {j+1}'
 if event in ('add','sub','compare') and len(w)==2 and all(type(v)==int for v in w):
  a,b=w;m=max(a,b);p=(2*(a+b+2)).bit_length();rr=m+1 if event=='add' else a if event=='sub' else 3
  g=2*(m+1) if event!='compare' else 1+(2*m if a==b else 0)
  return f'{a}+{b}+{rr}+4×{p}+{g}={a+b+rr+4*p+g}, construction '+('2' if event=='compare' else 'requires actual operands or measured size')
 if event in ('add','sub','compare','get','length') and h and all(type(v)==int for v in h):
  if event=='get' and any(x.get('route')=='in-range' for x in r.get('fragments',[])):return f'2+{h[1]}={2+h[1]}, construction 0'
  if event=='length' and type(headers[0].get('arity'))==int:
   c=max(1,headers[0]['arity'].bit_length());return f'1+{c}={1+c}, construction {c}'
  if event=='get' and all(x.get('kind')==k for x,k in zip(headers,['tuple','natural'])):return f'{sum(h)}+1={sum(h)+1}, construction 0 (common quote)'
  return f'{sum(h)}+1={sum(h)+1}, construction 0 (wrong kind)'
 return 'not enough obtained evidence for an independent price'
def compare(start,left,right):
 offset=0
 with open(left,'rb') as l,open(right,'rb') as r:
  for n,(a,b) in enumerate(itertools.zip_longest(l,r,fillvalue=b''),1):
   if a==b:offset+=len(a);continue
   delta=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
   x,e=parse(a);y,f=parse(b)
   raw={'line':n,'byte':offset+delta+1,'class':'difference','section':'E3-d'}
   if e or f:return dict(raw,category='transport',detail=f'left: {e or "whole line"}; right: {f or "whole line"}')
   if identity(x)!=identity(y):
    la=l.readline();rb=r.readline();xx,_=parse(la);yy,_=parse(rb)
    # One-row byte alignment proof (not recovery beyond one local deletion).
    if la==b:return dict(raw,category='missing-right',detail='next left line equals right line; one missing line, later rows not judged',site=x.get('site'))
    if rb==a:return dict(raw,category='extra-right',detail='next right line equals left line; one extra/duplicated line, later rows not judged',site=y.get('site'))
   p=pathdiff(x,y)
   if p is None:return dict(raw,category='encoding',detail='same JSON values; byte order/spacing/number/string spelling')
   path,av,bv=p;site=x.get('site');definition=x.get('definition');occ=x.get('occurrence')
   written=start.get('program',{}).get('definitions',{}).get(definition,{}).get('sites',{}).get(occ)
   out=dict(raw,category='field',field='.'.join(map(str,path)),site=site,event=x.get('event',x.get('transition',x.get('kind'))),visit=x.get('visit'),activation=x.get('activation'),section=section(x,path),left=pretty(av),right=pretty(bv),written=pretty(written))
   if any(k in B for k in path if isinstance(k,str)):out.update(price=price(x),left_request=x.get('requested'),right_request=y.get('requested'),left_debit=x.get('event_debit'),right_debit=y.get('event_debit'))
   return out
 return {'category':'equal','section':'E3-f','detail':'byte equal, not a correctness judgment'}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('start');p.add_argument('reference');p.add_argument('other');args=p.parse_args()
 try:d=compare(json.loads(Path(args.start).read_text()),args.reference,args.other)
 except (OSError,ValueError,RecursionError) as e:d={'category':'input-error','detail':str(e)[:180]}
 print(f"{d['category']}: line {d.get('line','—')}, byte {d.get('byte','—')}; {d.get('event','—')} at {d.get('site','—')} visit {d.get('visit','—')} activation {d.get('activation','—')}")
 if 'field' in d:
  print(f"member {d['field']}; written {d['written']}")
  print('reference '+d['left']);print('other '+d['right'])
 if 'price' in d:print('page price '+d['price']+f"; requests {d['left_request']} | {d['right_request']}; debits {d['left_debit']} | {d['right_debit']}")
 if 'detail' in d:print(d['detail'])
 print('consult '+d.get('section','E3-d')+'; the page decides, this tool judges nothing; the set checks equal records.')
if __name__=='__main__':main()
