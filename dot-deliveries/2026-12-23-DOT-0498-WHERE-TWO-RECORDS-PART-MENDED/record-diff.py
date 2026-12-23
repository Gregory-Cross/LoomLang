#!/usr/bin/env python3
"""Compare the first differing record only. No correctness verdict."""
import argparse,json,sys,hashlib,itertools,re
from pathlib import Path
class Number(str): pass
ABSENT=object()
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
  v=json.loads(raw,object_pairs_hook=obj,parse_int=Number,parse_float=Number,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('non-JSON constant')))
  return (v,None) if isinstance(v,dict) else (None,'nonobject record')
 except (ValueError,UnicodeError,RecursionError) as e:return None,'malformed JSON'
def lexical(v):
 if type(v)==Number:return str(v)
 if isinstance(v,list):return '['+','.join(map(lexical,v))+']'
 if isinstance(v,dict):return '{'+','.join(json.dumps(k,ensure_ascii=True)+':'+lexical(x) for k,x in v.items())+'}'
 return json.dumps(v,ensure_ascii=True,separators=(',',':'))
def pretty(v):
 if v is ABSENT:return '<absent>'
 s=lexical(v)
 return s if len(s)<=180 else s[:140]+'... (display sha256='+hashlib.sha256(s.encode()).hexdigest()[:16]+')'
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
def step(r):return ' / '.join(pretty(get(r,k)) for k in ('kind','event','transition','site','visit','activation'))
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
 unknown="can't be told from what was reached"
 event=get(r,'event');fs=get(r,'fragments')
 if not isinstance(fs,list):return unknown
 quotes=[x for x in fs if get(x,'phase')=='Quote']
 if len(quotes)!=1 or not fs or get(fs[0],'phase')!='Quote':return unknown
 q=quotes[0];req=get(r,'requested',ABSENT);deb=get(r,'event_debit',ABSENT)
 read='read requested='+pretty(req)+' debit='+pretty(deb)+'; '
 def result(w,c,src):
  return read+'derived W='+str(w)+' C='+str(c)+' from '+src
 if event in ('entry','literal','local','call'):return result(1,0,'E3-b row at Quote')
 if event in ('case','tuple'):
  hs=get(q,'contribution_reads');j=nat(get(q,'arity'))
  if not isinstance(hs,list) or j is None:return read+unknown
  h=[nat(get(x,'contribution')) for x in hs]
  if any(x is None or x<1 for x in h):return read+unknown
  if event=='case' and j==1 and len(h)==1:return result(h[0]+2,2,'Quote contribution')
  if event=='tuple' and j==len(h):return result(sum(h)+j+1,j+1,'Quote contributions and arity')
  return read+unknown
 headers=get(q,'operand_headers')
 if not isinstance(headers,list):return read+unknown
 kinds=[get(x,'kind') for x in headers];h=[nat(get(x,'contribution')) for x in headers];w=[nat(get(x,'width')) for x in headers]
 if event in ('add','sub','compare') and kinds==['natural','natural'] and all(x is not None and x>=1 for x in w):
  a,b=w;m=max(w);p=(2*(a+b+2)).bit_length();rr=m+1 if event=='add' else a if event=='sub' else 3
  work=a+b+rr+4*p+(2*(m+1) if event!='compare' else 1+(2*m if a==b else 0))
  if event=='compare':return result(work,2,'Quote widths')
  size=[nat(get(x,'construction')) for x in fs if get(x,'phase')=='SizePass']
  if len(size)==1 and size[0] is not None and size[0]>=1:
   c=size[0]
   lo,hi=((a+1,a+1) if a==b and a>=2 else (m,m+1)) if event=='add' else ((1,1) if a<b else (1,max(1,a-1)) if a==b else (1,a) if a==b+1 else (a-1,a))
   if not lo<=c<=hi:return read+'derived W='+str(work)+'; read SizePass construction='+str(c)+' outside possible widths; C '+unknown
   return read+'derived W='+str(work)+' from Quote widths; read SizePass construction='+str(c)+' (not independently verified)' 
  if event=='add' and a==b and a>=2:return result(work,a+1,'Quote widths (singleton)')
  if event=='sub' and (a<b or a==b and a<=2):return result(work,1,'Quote widths (singleton)')
  return read+'derived W='+str(work)+' from Quote widths; C '+unknown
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
  for n,(a,b) in enumerate(itertools.zip_longest(l,r,fillvalue=b''),1):
   if a==b:offset+=len(a);continue
   delta=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
   x,e=parse(a);y,f=parse(b)
   out=dict(line=n,byte=offset+delta+1,category='difference',section='E3-d')
   out.update(left_step=step(x),right_step=step(y))
   if not a or not b:return dict(out,category='EOF',detail='One side ended. Possible omission or extra final line. Later lines are not checked.'+(' Other side has malformed/cut record.' if (a and e) or (b and f) else ''))
   if e or f:return dict(out,category='transport',detail='left: '+str(e)+'; right: '+str(f))
   la=l.readline();rb=r.readline()
   matches=[]
   if la==b:matches.append('left')
   if rb==a:matches.append('right')
   if matches:return dict(out,category='possible alignment',detail='The next line on '+ ' and '.join(matches)+" equals the other side's line. Possible omission or change of order. Later lines are not checked.")
   p=pathdiff(x,y)
   if p is None:return dict(out,category='encoding',detail='Same parsed members; byte spelling or order differs.')
   path,av,bv=p
   out.update(category='field',field=fieldname(path),section=section(x,path)+' | '+section(y,path),left=pretty(av),right=pretty(bv),left_price=price(x),right_price=price(y))
   return out
 return dict(category='equal',section='E3-f',detail='Equal supplied bytes.')
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('start');p.add_argument('reference');p.add_argument('other');args=p.parse_args()
 try:
  start,error=parse(Path(args.start).read_bytes().rstrip(b'\n')+b'\n')
  if error:raise ValueError(error)
  d=compare(start,args.reference,args.other)
 except (OSError,ValueError,RecursionError,UnicodeError) as e:d=dict(category='input-error',detail='Cannot examine input')
 print(d['category']+': first byte that differs '+str(d.get('byte','none'))+'; line '+str(d.get('line','none')))
 if 'left_step' in d:print('left step '+d['left_step']);print('right step '+d['right_step'])
 if 'field' in d:
  print('first member that differs, in the order of the page: '+d['field'])
  print('left '+d['left']+' | right '+d['right'])
  print('left from this side\'s record: '+d['left_price']);print('right from this side\'s record: '+d['right_price'])
 if 'detail' in d:print(d['detail'])
 print('consult '+d.get('section','E3-d')+'; cause not established by comparison.')
 print('Work out both sides from the start and the part that agrees. Equal bytes alone say neither that a run is complete nor that it is right.')
if __name__=='__main__':main()
