#!/usr/bin/env python3
"""Compare the first differing record only. No correctness verdict."""
import argparse,json,sys,hashlib,itertools,re
from pathlib import Path
class Number(str): pass
ABSENT=object()
MAX_LINE=16*1024*1024
MAX_DEPTH=400
def parse(raw):
 if not raw:return None,'EOF'
 if len(raw)>MAX_LINE:return None,'line size limit (16 MiB)'
 if not raw.endswith(b'\n'):return None,'missing LF; possible cut record'
 def obj(p):
  d={}
  for k,v in p:
   if k in d:raise ValueError('duplicate key')
   d[k]=v
  return d
 try:
  v=json.loads(raw,object_pairs_hook=obj,parse_int=Number,parse_float=Number,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('non-JSON constant')))
  if not isinstance(v,dict):return None,'nonobject record'
  pending=[(v,0)]
  while pending:
   x,d=pending.pop()
   if d>MAX_DEPTH:return None,'nesting limit (400)'
   if isinstance(x,dict):pending.extend((i,d+1) for i in x.values())
   elif isinstance(x,list):pending.extend((i,d+1) for i in x)
  return v,None
 except RecursionError:return None,'decoder nesting limit'
 except (ValueError,UnicodeError):return None,'this tool could not decode a unique-key JSON object'
def lexical(v):
 if type(v)==Number:return str(v)
 if isinstance(v,list):return '['+','.join(map(lexical,v))+']'
 if isinstance(v,dict):return '{'+','.join(json.dumps(k,ensure_ascii=True)+':'+lexical(x) for k,x in v.items())+'}'
 return json.dumps(v,ensure_ascii=True,separators=(',',':'))
def pretty(v):
 if v is ABSENT:return '<absent>'
 try:s=lexical(v)
 except RecursionError:return "<display nesting limit>"
 return s if len(s)<=180 else s[:140]+'... (display UTF-8 SHA-256 prefix='+hashlib.sha256(s.encode()).hexdigest()[:16]+')'
def fieldname(path):return '$'+''.join('['+str(k)+']' if isinstance(k,int) else '['+pretty(k)+']' for k in path)
def pathdiff(a,b,p=()):
 if type(a)!=type(b):return p,a,b
 if isinstance(a,dict):
  for k in sorted(a.keys()|b.keys()):
   if k not in a:return p+(k,),ABSENT,b[k]
   if k not in b:return p+(k,),a[k],ABSENT
   z=pathdiff(a[k],b[k],p+(k,))
   if z:return z
 elif isinstance(a,list):
  for i,(x,y) in enumerate(zip(a,b)):
   z=pathdiff(x,y,p+(i,))
   if z:return z
  if len(a)!=len(b):
   i=min(len(a),len(b));return p+(i,),a[i] if i<len(a) else ABSENT,b[i] if i<len(b) else ABSENT
 elif a!=b:return p,a,b
 return None
def get(d,k,default=None):return d.get(k,default) if isinstance(d,dict) else default
def identity(r):return tuple(get(r,k) for k in ('kind','transition','event','definition','occurrence','visit','activation','committed_prefix_before','committed_prefix'))
def step(r):return ' / '.join(pretty(get(r,k,ABSENT)) for k in ('kind','event','transition','site','visit','activation'))
def nat(v):
 # Amount calculations intentionally bounded; lexical comparison itself has no digit limit.
 if type(v)==Number and len(v)<=1000 and re.fullmatch(r'0|[1-9][0-9]*',v):return int(v)
 return None
def integer(v):return nat(v)
def section(row,path):
 key=path[-1] if path else ''
 head=path[0] if path else ''
 if head=='start_context':
  if 'descriptors' in path:return 'E3-a / E3-e'
  return 'E3-a / E3-e / E3-h'
 if get(row,'kind')=='pre-entry':return 'E3-d'
 if head in ('requested','deficits'):return 'E3-b / E3-e / E3-h'
 if head=='fragments':
  phases=get(row,'fragments',[])
  phase=get(phases[path[1]],'phase') if isinstance(phases,list) and len(path)>1 and isinstance(path[1],int) and path[1]<len(phases) else None
  if phase in ('Quote','WorkCheck','PairCheck','WorkHold','SizePass','ConstructionCheck','FullHold','Release','PositionCheck'):return 'E3-b / E3-e / E3-h'
  if phase in ('Stage','Commit'):return 'E3-b / E3-c / E3-h'
  return 'E3-e / E3-h'
 if head in ('source','pending_arguments','pending_primitives','pending_construction','pending_loops','visit','activation','terminal'):return 'E3-c / E3-e / E3-h'
 if head in ('initial','balances_before','settled','attempted_debit','event_debit','latest_debit','committed_pair','holds_reached','holds_released','holds_consumed','outstanding','held_account'):return 'E3-b / E3-e / E3-h'
 if get(row,'kind') in ('public-projection','private-structure'):return 'E3-e / E3-h'
 if head=='init':return 'No identified sentence for this path'
 return 'E3-h (consult row; no cause determined)'
def price(r):
 unknown="no estimate from this tool"
 event=get(r,'event');fs=get(r,'fragments')
 read='read requested='+pretty(get(r,'requested',ABSENT))+'; reported paid (event_debit)='+pretty(get(r,'event_debit',ABSENT))+'; reported missing (deficits)='+pretty(get(r,'deficits',ABSENT))+'; '
 if not isinstance(fs,list):return read+unknown
 quotes=[x for x in fs if get(x,'phase')=='Quote']
 if len(quotes)!=1 or not fs or get(fs[0],'phase')!='Quote':return read+unknown
 q=quotes[0];req=get(r,'requested',ABSENT);deb=get(r,'event_debit',ABSENT)
 def result(w,c,src):
  return read+'conditional estimate W='+pretty(Number(str(w)))+' C='+pretty(Number(str(c)))+' from '+src
 if event in ('entry','literal','local','call'):return result(1,0,'E3-b row at Quote')
 if event in ('case','tuple'):
  if type(get(q,'arity')) is Number and len(q['arity'])>1000:
   return read+'price number length limit (1000 digits); no estimate'
  hs=get(q,'contribution_reads');j=nat(get(q,'arity'))
  if not isinstance(hs,list) or j is None:return read+unknown
  h=[nat(get(x,'contribution')) for x in hs]
  if any(type(get(x,'contribution'))==Number and len(get(x,'contribution'))>1000 for x in hs):return read+'price number length limit (1000 digits); no estimate'
  if any(x is None or x<1 for x in h):return read+unknown
  widths={}
  for x,v in zip(hs,h):
   ref=get(x,'reference',ABSENT)
   if ref is not ABSENT and widths.setdefault(lexical(ref),v)!=v:return read+"two reads of one name on this side don't agree; no estimate"
  if event=='case' and j==1 and len(h)==1:return result(h[0]+2,2,'Quote contribution')
  if event=='tuple' and j==len(h):return result(sum(h)+j+1,j+1,'Quote contributions and arity')
  return read+unknown
 headers=get(q,'operand_headers')
 if not isinstance(headers,list):return read+unknown
 kinds=[get(x,'kind') for x in headers];h=[nat(get(x,'contribution')) for x in headers];w=[nat(get(x,'width')) for x in headers]
 if any(type(get(x,k))==Number and len(get(x,k))>1000 for x in headers for k in ('contribution','width','arity')):return read+'price number length limit (1000 digits); no estimate'
 if any((k in ('tuple','case') and v is not None and v!=1) or (k=='natural' and v is not None and width is not None and (v!=width or width<1)) for k,v,width in zip(kinds,h,w)):return read+"the headers on this side don't agree; no estimate"
 if any(k not in ('natural','tuple','case') or v is None or v<1 or (k=='natural' and width is None) for k,v,width in zip(kinds,h,w)):return read+'missing or inconsistent header evidence; no estimate'
 if len(headers)==2:
  # Equal names prove equal contents (E3-b), so their headers must agree.
  left_ref,right_ref=(get(item,'reference',ABSENT) for item in headers)
  if left_ref is not ABSENT and right_ref is not ABSENT and pathdiff(left_ref,right_ref) is None:
   if kinds[0]!=kinds[1] or h[0]!=h[1] or (kinds[0]=='natural' and w[0]!=w[1]):
    return read+"the headers on this side don't agree; no estimate"
 if event in ('add','sub','compare') and kinds==['natural','natural'] and all(x is not None and x>=1 for x in w):
  a,b=w;m=max(w);p=(2*(a+b+2)).bit_length();rr=m+1 if event=='add' else a if event=='sub' else 3
  work=a+b+rr+4*p+(2*(m+1) if event!='compare' else 1+(2*m if a==b else 0))
  if event=='compare':return result(work,2,'Quote widths')
  if any(get(x,'phase')=='SizePass' and type(get(x,'construction')) is Number and len(x['construction'])>1000 for x in fs):
   return read+'price number length limit (1000 digits); no estimate'
  size=[nat(get(x,'construction')) for x in fs if get(x,'phase')=='SizePass']
  if len(size)==1 and size[0] is not None and size[0]>=1:
   c=size[0]
   lo,hi=((a+1,a+1) if a==b and a>=2 else (m,m+1)) if event=='add' else ((1,1) if a<b else (1,max(1,a-1)) if a==b else (1,a) if a==b+1 else (a-1,a))
   if not lo<=c<=hi:return read+'conditional estimate W='+pretty(Number(str(work)))+'; read SizePass construction='+str(c)+' outside possible widths; C '+unknown
   return read+'conditional estimate W='+pretty(Number(str(work)))+' from Quote widths; read SizePass construction='+str(c)+' (not independently verified)'
  if event=='add' and a==b and a>=2:return result(work,a+1,'Quote widths (singleton)')
  if event=='sub' and (a<b or a==b and a<=2):return result(work,1,'Quote widths (singleton)')
  return read+'conditional estimate W='+pretty(Number(str(work)))+' from Quote widths; C '+unknown
 if event in ('add','sub','compare','get','length') and len(headers)==(1 if event=='length' else 2) and all(x is not None and x>=1 for x in h) and all(x in ('natural','tuple','case') for x in kinds):
  if event=='length' and kinds==['tuple']:
   j=nat(get(headers[0],'arity'))
   if j is not None:
    c=max(1,j.bit_length());return result(1+c,c,'Quote arity')
   return read+unknown
  if event=='get' and kinds==['tuple','natural']:
   return result(sum(h)+1,0,'Quote contributions (common request)')
  if event in ('add','sub','compare') and kinds==['natural','natural']:return read+unknown
  return result(sum(h)+1,0,'Quote contributions (wrong kind)')
 return read+unknown
def compare(start,left,right):
 offset=0
 with open(left,'rb') as l,open(right,'rb') as r:
  for n in itertools.count(1):
   a,b=l.readline(MAX_LINE+1),r.readline(MAX_LINE+1)
   if not a and not b:break
   if a==b and len(a)<=MAX_LINE:offset+=len(a);continue
   delta=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
   out=dict(line=n,byte=offset+delta+1,category='difference',section='E3-d')
   if len(a)>MAX_LINE or len(b)>MAX_LINE:
    return dict(out,category='limit',known=a!=b,detail='line size limit (16 MiB); left/right examined prefixes only; later bytes unchecked')
   x,e=parse(a);y,f=parse(b)
   out.update(left_step=step(x),right_step=step(y))
   if not a or not b:return dict(out,category='EOF',detail=('Left' if not a else 'Right')+' ended. Unmatched line on the other side: '+((f if not a else e) or 'object parsed by this tool')+'. Later lines unchecked.')
   if e or f:return dict(out,category='undecoded line',detail='left: '+(e or 'object parsed by this tool')+' | right: '+(f or 'object parsed by this tool'))
   la=l.readline(MAX_LINE+1);rb=r.readline(MAX_LINE+1)
   matches=[]
   if la==b:matches.append('left')
   if rb==a:matches.append('right')
   if matches:out['detail']='Next line matches opposite current line on: '+', '.join(matches)+'. Possible omission or change of order, repetition or swap. One line ahead inspected on each side.'
   elif len(la)>MAX_LINE or len(rb)>MAX_LINE:out['detail']='lookahead line size limit (16 MiB); alignment unknown'
   try:p=pathdiff(x,y)
   except RecursionError:return dict(out,category='limit',detail='comparison nesting limit; later lines unchecked')
   if p is None:
    out.update(category='encoding')
    out['detail']=out.get('detail','')+' Same parsed members; byte spelling or order differs.'
    return out
   path,av,bv=p
   out.update(category='field',field=fieldname(path),section=section(x,path)+' | '+section(y,path),left=pretty(av),right=pretty(bv))
   if 'observer' in x and 'observer' in y and x['observer']!=y['observer']:
    out['mixed_observer']=True
    out['detail']=out.get('detail','')+' Reported observers differ; outside the same-observer contract. No pricing estimates.'
   else:
    for label,row in (('left_price',x),('right_price',y)):
     try:out[label]=price(row)
     except ValueError:out[label]='local decimal conversion limit. No estimate.'
     except RecursionError:out[label]='local comparison nesting limit. No estimate.'
   return out
 return dict(category='equal',section='E3-f',detail='Equal supplied bytes; content not validated.')
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('start');p.add_argument('reference');p.add_argument('other');args=p.parse_args()
 digest='unavailable'
 try:
  with open(args.start,'rb') as f:raw=f.read(MAX_LINE+1)
  if len(raw)>MAX_LINE:raise ValueError('start size limit (16 MiB)')
  digest=hashlib.sha256(raw).hexdigest()
  start,error=parse(raw.rstrip(b'\n')+b'\n')
  if error:raise ValueError(error)
  d=compare(start,args.reference,args.other)
 except (OSError,ValueError,RecursionError,UnicodeError) as e:d=dict(category='input-error',detail='Cannot examine input: '+(str(e) if isinstance(e,ValueError) else type(e).__name__))
 if 'byte' in d and not d.get('known',True):
  print('limit on line '+str(d['line'])+'. Equal through byte '+str(d['byte']-1)+'. first unexamined byte position '+str(d['byte'])+' may be EOF.')
 elif 'byte' in d:
  print(d['category']+': first differing byte '+str(d['byte'])+' on line '+str(d['line']))
 else:print(d['category'])
 if 'left_step' in d:print('left reported step '+d['left_step']);print('right reported step '+d['right_step'])
 if 'field' in d:
  print('first path in sorted comparison (numbers by spelling): '+d['field'])
  print('left '+d['left']+' | right '+d['right'])
  if 'left_price' in d:
   print("left from this side's record: "+d['left_price']);print("right from this side's record: "+d['right_price'])
 if 'detail' in d:print(d['detail'])
 print(('' if d.get('mixed_observer') else 'Consult '+d.get('section','E3-d')+'. ')+'The edition decides. Comparison establishes no cause. Start SHA-256 (supplied bytes only): '+digest)
 print('Work out both sides from the start and the part that agrees. Equal bytes alone say neither that a run is complete nor that it is right.')
if __name__=='__main__':main()
