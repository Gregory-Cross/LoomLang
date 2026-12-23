from pathlib import Path
import json,csv,collections,hashlib,base64,gzip,io,statistics
D=Path(__file__).resolve().parent
def tab(n):return list(csv.DictReader((D/n).open(),delimiter='\t'))
def sum3(xs):
 r=[0,0,0]
 for x in xs:
  for i,k in enumerate('WCE'):r[i]+=int(x[k])
 return r
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 starts=list(map(json.loads,(D/'REWRITE-CASES.jsonl').open()));assert len(starts)==40
 a=json.load(open(D/'SITE-COUNTS-ARCHIVE.json'))
 raw=b''.join(base64.b64decode((D/c['path']).read_bytes())for c in a['chunks'])
 for c in a['chunks']:
  b=(D/c['path']).read_bytes();assert len(b)==c['bytes'] and sha(b)==c['sha256']
 assert sha(raw)==a['compressed_sha256']and len(raw)==a['compressed_bytes']
 b=gzip.decompress(raw);assert sha(b)==a['sha256'] and len(b)==a['bytes']
 site=list(csv.DictReader(io.StringIO(b.decode()),delimiter='\t'));bucket=tab('START-BUCKETS.tsv');dc=tab('DEFINITION-COST.tsv')
 groups=collections.defaultdict(list);br=collections.defaultdict(list);byrow=collections.defaultdict(list)
 for s in site:groups[s['card'],s['key']].append(s);byrow[s['row']].append(s)
 for s in bucket:br[s['card'],s['key']].append(s)
 for s in starts:
  k=s['card'],s['key'];assert sum3(groups[k])==sum3(br[k])==s['price']==s['expected']==s['prior_native']
  assert [u-v+w for u,v,w in zip(s['price'],s['removed'],s['added'])]==s['hypothetical']
  if s['multiply']:
   assert len(s['multiply'])==s['multiplications']
   assert [sum(q['old'][i]for q in s['multiply'])for i in range(3)]==s['removed']
   assert [sum(q['new'][i]for q in s['multiply'])for i in range(3)]==s['added']
   for q in s['multiply']:
    x,y=q['x'],q['y'];a=max(1,x.bit_length());b=max(1,y.bit_length());p=(2*(a+b+2)).bit_length()
    assert q['new']==[4*(a+b)+8*p+2*a*b,max(1,(x*y).bit_length()),1]
 row=tab('ROWS.tsv')
 assert all(sum3(byrow[r['row']])==[int(r[k])for k in 'WCE']for r in row)
 assert sum3(site)==sum3(bucket)==sum3(dc)==sum3(row)==[731802,56667,136141]
 def total(s):return dict(n=len(s),old=sum(x['price'][0]for x in s),new=sum(x['hypothetical'][0]for x in s),saving=sum(x['price'][0]-x['hypothetical'][0]for x in s),products=sum(x['multiplications']for x in s))
 def ranks(rows):
  c=collections.Counter()
  for x in rows:c[x['category']]+=int(x['W'])
  return c.most_common()
 cards=sorted(set(x['card']for x in starts));by={k:total([x for x in starts if x['card']==k])for k in cards}
 leave={k:dict(**total([x for x in starts if x['card']!=k]),ranks=ranks([x for x in bucket if x['card']!=k]))for k in cards}
 for v in leave.values():v['saving_percent']=100*v['saving']/v['old']
 variants={label:dict(whole_W=cost,saving=cost-523544,percent=100*(cost-523544)/cost)for label,cost in [('old',731802),('peer_A',671721),('peer_B',632052),('peer_D',606589)]}
 data=dict(site_rows=len(site),start_matches=40,ledger_totals=sum3(site),old_removed=[sum(x['removed'][i]for x in starts)for i in range(3)],new_added=[sum(x['added'][i]for x in starts)for i in range(3)],all=total(starts),by_card=by,leave_one_out=leave,all_rank=ranks(bucket),median_start_percent=statistics.median(100*(x['price'][0]-x['hypothetical'][0])/x['price'][0]for x in starts),no_multiplications=sum(x['multiplications']==0 for x in starts),operand_rows_retained=sum(len(x['multiply'])for x in starts),peer_variant_arithmetic=variants,peer_D_without_Pell='0.6% reported by peer; exact component totals unavailable',peer_A_without_Pell='1.2% reported by peer; exact component totals unavailable',peer_B_without_Pell='0.9% reported by peer; exact component totals unavailable')
 print(json.dumps(data,indent=2))
if __name__=='__main__':main()
