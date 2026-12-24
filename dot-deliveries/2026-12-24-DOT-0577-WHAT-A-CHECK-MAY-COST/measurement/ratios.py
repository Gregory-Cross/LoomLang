import sys,json,pathlib,collections,statistics
sys.path[:0]=[str(pathlib.Path(__file__).resolve().parents[1]/'delivery')]
import bound as B
import measure as M
def bits(x):return max(1,x.bit_length())
def pw(a,b):return bits(2*(a+b+2))
def h(v):return bits(v) if type(v)==int else 1
N=('case','option',2,0,())
def get(v,i):return (3,v[i]) if isinstance(v,tuple) and not B.iscase(v) and len(v)>i else (h(v)+2,N)
def cmp(a,b):
 if type(a)==type(b)==int:
  x,y=bits(a),bits(b);return (x+y+4+4*pw(x,y)+(2*x if x==y else 0),2)
 return (h(a)+h(b)+1,0)
def calc(k,v):
 w,a=get(v,0);z,b=get(v,1)
 if k=='06':
  if type(b)!=int:return None
  d=bits(b);c=cmp(2*b,a)
  return (9+w+z+2*d+3*(d+1)+4*pw(d,d)+c[0],bits(2*b)+c[1])
 c=cmp(a,b);p=(10+w+z+c[0],c[1])
 if type(a)==type(b)==int:
  if a==b:p=B.plus(p,(1,0))
  elif a>b:
   x,y=bits(a),bits(b);p=B.plus(p,(2+x+y+x+4*pw(x,y)+2*(max(x,y)+1),bits(a-b)))
 return p
def main():
 q=M.Q; rows=[]
 for p in sorted((q/'mwork').glob('panel-*.jsonl')):
  rows.extend(json.loads(l) for l in p.read_text().splitlines())
 vals={(k,i):v for k,i,v,g in M.panel()}
 assert len(rows)==604
 by=collections.defaultdict(list)
 for r in rows:by[(r['program'],r['id'],r['edition'])].append(r)
 assert len(by)==302
 out=[];groups=collections.defaultdict(list)
 for (k,i,e),r in sorted(by.items()):
  assert len(r)==2 and len({x['observer'] for x in r})==2
  a,b=r;assert a['status']==b['status'] and a.get('paid')==b.get('paid'),(a,b)
  v=vals[k,i]; paid=a.get('paid')
  assert paid and a['status'] in ('return','failure'),a
  p=B.bound(v) if k=='08' else calc(k,v)
  assert p is not None
  s=B.size(v) if k=='08' else [M.size(v)]
  assert all(x<=y for x,y in zip(paid,p)),(k,i,paid,p)
  if k!='08':assert tuple(paid)==p,(k,i,paid,p)
  o=dict(program=k,id=i,edition=e,paid=paid,formula=p,size=s,ratio=[round(y/x,6) if x else None for x,y in zip(paid,p)],start_value_sha=a['value_sha'],bytes=[x['bytes'] for x in r],record_sha=[x['record_sha'] for x in r])
  # No raw record content; paid totals and hashes of public-input runs only.
  out.append(o)
  cat='shelf' if i.startswith('input') else 'model' if i.startswith('model') else ('right','wrong','malformed')[int(i[6:])%3] if k=='08' else 'fresh'
  groups[(k,e,cat)].append(o)
 for r in out:
  print(json.dumps(r,separators=(',',':')))
 for tag,g in sorted(groups.items()):
  print(tag,'count',len(g),'ratio',[(min(a),statistics.median(a),max(a)) if a else None for j in range(2) for a in [[r['ratio'][j] for r in g if r['ratio'][j] is not None]]],file=sys.stderr)
 # Match equal (D,L,I,R) sizes across distinct right/wrong.
 a=groups['08',4,'right'];b=groups['08',4,'wrong'];pairs=[(r,s) for r in a for s in b if r['size']==s['size']]
 print('same-size right/wrong pairs',len(pairs),file=sys.stderr)
 for j in range(2):
  p=max(pairs,key=lambda x:x[1]['paid'][j]/max(1,x[0]['paid'][j]));print('max wrong/right',j,p[0]['id'],p[1]['id'],p[0]['paid'],p[1]['paid'],p[0]['size'],file=sys.stderr)
 print('all 06/07 exact, every bound >= actual; 200 distinct generated content inputs + 12 earlier',file=sys.stderr)
if __name__=='__main__':main()
