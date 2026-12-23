import csv,json,hashlib,collections,sys
from pathlib import Path
root=Path(sys.argv[1]);out=root/'delivery'; inp=root/'inputs/dot-deliveries'
rows=list(map(json.loads,(out/'PROGRAMS.jsonl').read_text().splitlines())); assert len(rows)==40 and all(r['status']=='MATCH' for r in rows)
graphs={}
for r in rows:
 p=next(inp.glob('*-'+r['card']+'-*'))/r['graph']; a=json.loads(p.read_text());g=a.get('program',a)
 graphs[r['graph_sha']]=(r['card'],r['graph'],g,len(p.read_bytes().splitlines()))
arith=set('mixed add cmp ladder nmul mulmix mul size diff packneg neg sub fromnat div divnn divnp divpn divpp q_rem q_quot q_size q_magpack q_gcd q_normal q_red q_z_add q_z_sub q_z_cmp q_z_mul q_z_neg q_z_size q_z_fromnat'.split())
arith.update('f_remint f_res f_mmul f_fieldrem f_step f_addmod f_submod'.split())
arith.update('frac_z_add frac_z_sub frac_z_cmp frac_z_mul frac_z_neg frac_z_size frac_z_fromnat frac_addcore frac_subcore frac_mulcore frac_divcore frac_cmpcore frac_negcore frac_invcore frac_eqcore frac_magpack frac_normal frac_red frac_quot frac_rem frac_gcd frac_recipval frac_rawadd frac_rawsub frac_rawmul'.split())
compare=set('eq le lt natok isnat eqtag orderNat q_nat_eq q_isnat q_order_eq z_order_eq z_order_nat z_isnat frac_nat_eq frac_isnat'.split())
guard=set('vecscan vecok rowscan matok z_isint q_isint frac_isint frac_solvevalid frac_read frac_status frac_rawstatus f_valid f_len f_top f_monic f_prime f_resvalid f_natpoly mask maskLoop pot potLoop signed vertex edgeValid edgesValid rowValid vector rows ids distinct distinctPrior'.split())
def category(d,s,row,g):
 if d in arith:return 'arithmetic library'
 if d in compare:return 'comparison/kind wrappers'
 if d in guard:return 'shape validations'
 if d in ('bridge','f_bridge','identity'):return 'analysis bridge'
 site=g['definitions'][d]['sites'].get(s)
 if site and site[0]=='call' and site[1]==d:return 'self-loop call'
 if row.startswith(('get.','length.','tuple.','case.')):return 'representation operations'
 return 'other algorithm'
def plus(counter,k,v):
 x=counter.setdefault(k,[0,0,0]);x[:]=[a+b for a,b in zip(x,v)]
static={};allcalls=collections.Counter();namefreq=collections.Counter(); sitecat={}
for sha,(n,f,g,physical) in graphs.items():
 c=collections.Counter();dc=collections.Counter()
 for d,df in g['definitions'].items():
  namefreq[d]+=1
  for s,site in df['sites'].items():
   op=site[0];c[op]+=1
   row={'get':'get.inside','length':'length.tuple','tuple':'tuple.form','case':'case.form'}.get(op,op)
   cat=category(d,s,row,g);sitecat[sha,d,s]=cat
   dc[cat]+=1
   if op=='call':allcalls[site[1]]+=1
 static[sha]=dict(card=n,graph=f,physical_lines=physical,definitions=len(g['definitions']),sites=sum(c.values()),logical_lines=sum(c.values())+len(g['definitions']),ops=dict(c),categories=dict(dc),self_call_sites=sum(1 for d,df in g['definitions'].items() for s in df['sites'].values() if s[0]=='call' and s[1]==d),ruled_defs=sum('rules' in f for f in g['definitions'].values()))
(out/'STATIC.json').write_text(json.dumps(static,indent=2)+'\n')
idx={(r['card'],r['key']):r for r in rows};cats={};det={};per={}; rowtot={};calls={};defvis={}
for r in rows:
 for name,c in r['calls'].items():calls[name]=calls.get(name,0)+c
for r in csv.DictReader((out/'SITE-COUNTS.tsv').open(),delimiter='\t'):
 n,key,d,s,row=(r[k] for k in ('card','key','definition','site','row'));v=[int(r[k]) for k in ('W','C','E')];entry=idx[n,key];sha=entry['graph_sha'];g=graphs[sha][2];cat=category(d,s,row,g)
 plus(cats,cat,v);plus(per,(n,key,cat),v);plus(det,(n,d,cat),v);plus(rowtot,row,v)
 if s!='entry':plus(defvis,(sha,d,s),v)
for r in rows:
 sums=[sum(v[i] for (n,k,c),v in per.items() if (n,k)==(r['card'],r['key'])) for i in range(3)]
 assert sums==r['price']
def write(name,head,items):
 with (out/name).open('w') as f:
  f.write(head+'\n')
  for k,v in items:f.write('\t'.join(str(x) for x in ((k,) if isinstance(k,str) else k)+tuple(v))+'\n')
write('BUCKETS.tsv','category\tW\tC\tE',sorted(cats.items(),key=lambda r:-r[1][0]))
write('DEFINITION-COST.tsv','card\tdefinition\tcategory\tW\tC\tE',sorted(det.items()))
write('START-BUCKETS.tsv','card\tkey\tcategory\tW\tC\tE',sorted(per.items()))
write('ROWS.tsv','row\tW\tC\tE',sorted(rowtot.items(),key=lambda r:-r[1][0]))
write('STATIC-CALLS.tsv','definition\twritten_call_sites\tdynamic_invocations\tgraphs_containing_name',[(k,(allcalls[k],calls.get(k,0),namefreq[k])) for k in sorted(namefreq)])
print('graphs',len(graphs),'logical',sum(x['logical_lines'] for x in static.values()),'defs',sum(x['definitions'] for x in static.values()),'sites',sum(x['sites'] for x in static.values()))
print('total',*[sum(r['price'][i] for r in rows) for i in range(3)])
print('native',sum(r['prior_native'] is not None for r in rows));print('buckets',cats)
print('static',collections.Counter({k:sum(s['ops'].get(k,0) for s in static.values()) for k in set(k for s in static.values() for k in s['ops'])}))
print('top repeated',namefreq.most_common(20),'dynamic calls',sorted(calls.items(),key=lambda k:-k[1])[:20])
print('static categories', {k:sum(s['categories'].get(k,0) for s in static.values()) for k in cats})
