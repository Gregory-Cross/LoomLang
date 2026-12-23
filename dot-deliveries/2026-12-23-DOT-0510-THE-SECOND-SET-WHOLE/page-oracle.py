"""Closed-form separate derivation from E3-b table and E3-e stop/linked rules.
No model import, no evaluator records. All generated names are checked against actual syntax shape before using corresponding formula."""
import pathlib,json,re
p=pathlib.Path(__file__).resolve().parent/'second-set'
rows=[]
for f in sorted((p/'documents').glob('*.json')):
 d=json.loads(f.read_text());name=d['start'];W,C=d['grant']['W'],d['grant']['C']
 if name.startswith('get-'):
  _,nn,ii,*tags=name.split('-');n,i=int(nn),int(ii)
  assert len(d['pool']['a'][1])==n;assert [d['pool'][v] for v in d['pool']['a'][1]]==list(range(100,100+n))
  q=2+max(1,i.bit_length());pref=3+(4 if 'nested' in tags else 0)
  if 'hold' in tags:paid=0;result={'stop':{'cause':'synthetic-test'}}
  elif 'commit' in tags:paid=q;result={'stop':{'cause':'synthetic-test'}}
  else:paid=q;result={'result':100+i if i<n else 'option.0(⟨⟩)'}
  total=[pref+paid,0];sel=[paid,0]
  reason='entry and two reads = 3; nested first get costs extra two reads and [3,0], but original tuple read reused? Nested prefix: entry + tuple read + zero read + first get3 + outer index read = 7.'
 elif name.startswith('compare-'):
  n=int(name.split('-')[1]);x,y=d['pool']['a'],d['pool']['b'];assert x==2**(n-1)+1 and y==2**(n-1)
  q=4*n+4+4*(2*(2*n+2)).bit_length();total=[3+q,2];sel=[q,2];result={'result':'order.2(⟨⟩)'};reason='E3-b compare.same-width, paired price; low bit differs and greater.'
 elif name.startswith('let-'):
  n=int(name.split('-')[1]);assert sum(v[0]=='let' for v in d['program']['definitions']['d']['sites'].values())==n
  total=[n+2,0];sel=[1,0];result={'result':2};reason='E3-b let structural, each initializer local costs 1, final local costs 1.'
 else:raise ValueError(name)
 rows.append(dict(name=name,total=total,ordinary=result,linked=result|{'selected_debit':sel,'available':[W-total[0],C-total[1]]},reason=reason))
(p/'page-derivations.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
