"""Read and summarize sealed/final JSONL evidence. Does not execute E3 or modify inputs."""
import collections,json,sys
from pathlib import Path

def read(path):return [json.loads(x) for x in Path(path).read_text().splitlines() if x]
M,A,L,F,E=map(read,sys.argv[1:6]);panel=json.loads(Path('PANEL.json').read_text());out=Path(sys.argv[6]);out.mkdir(exist_ok=True)
assert len(M)==1124 and len(L)==271 and len({(x['id'],x['arm']) for x in M})==1124
assert len(A)==len({(x['id'],x['arm']) for x in A})==1124
assert {(x['id'],x['arm'])for x in M}=={(x['id'],x['arm'])for x in A}
assert all(x['same'] for x in L)
mm={(x['id'],x['arm']):x for x in M}
counts={};details={}
for r in A:
 if r.get('model_match'):
  m=mm[r['id'],r['arm']];assert r['outcome']=='return' and r['incomplete'] is None and r['result']==m['rendered'] and r['sum_agrees'] and all(r[k]==m[k] for k in ['W','C','events'])
 key=r['arm']+'-'+('wrong' if r.get('class') else 'good')
 counts.setdefault(key,collections.Counter());counts[key]['planned']+=1
 if r.get('model_match'):counts[key]['exact_matches']+=1
 elif r.get('outcome','').startswith('NOT RUN'):counts[key]['not_run']+=1
 elif r.get('incomplete'):counts[key]['incomplete_'+str(r['incomplete'])]+=1
 else:counts[key]['mismatch']+=1
 if r.get('wrong_refused'):counts[key]['wrong_refused']+=1
 if key=='checker-good':counts[key]['fallback' if 'fallback' in r['provenance'] else 'fed_actual_word']+=1
 if r.get('incomplete'):details.setdefault(str(r['incomplete']),[]).append((r['id'],r['arm']))
summary={'model_rows':len(M),'lean_same':sum(r['same'] for r in L),'native_rows':len(A),'groups':{k:dict(v) for k,v in counts.items()},'native_child_seconds_excluding_smoke':sum(x.get('wall_s',0) for x in A),'native_stdout_bytes':sum(x.get('stdout_bytes',0)for x in A),'max_stdout_bytes':max(x.get('stdout_bytes',0)for x in A),'cap_ids':details}
(out/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
rows=['n\tpartitions\tconstructor_W_min\tconstructor_W_max\tconstructor_C_min\tconstructor_C_max\tchecker_W_min\tchecker_W_max\tchecker_C_min\tchecker_C_max\tnative_constructor_matches\tnative_checker_matches']
for n in range(1,15):
 z=[x for x in M if x.get('n')==n];c=[x for x in z if x['arm']=='constructor'];v=[x for x in z if x['arm']=='checker']
 row=[n,len(c),min(x['W']for x in c),max(x['W']for x in c),min(x['C']for x in c),max(x['C']for x in c),min(x['W']for x in v),max(x['W']for x in v),min(x['C']for x in v),max(x['C']for x in v),sum(x.get('model_match',False)for x in A if x['arm']=='constructor' and x.get('n')==n),sum(x.get('model_match',False)for x in A if x['arm']=='checker' and x.get('n')==n)]
 rows.append('\t'.join(map(str,row)))
(out/'PRICE-PANEL.tsv').write_text('\n'.join(rows)+'\n')
front=['grid\tarm\tfamily\tlargest_measured_fit\tW_at_fit\tC_at_fit\tfirst_bracket_over\tW_over_required_prefix\tother_stops']
for tag,rs in [('initial',F),('extension',E)]:
 for s in [x for x in rs if x.get('summary')]:
  ff=[x for x in rs if not x.get('summary') and x['arm']==s['arm'] and x['family']==s['family']]
  fit=s['largest_measured_fit'];over=s['first_bracket_over'];f=[x for x in ff if x['n']==fit and x['outcome']=='return'];q=[x for x in ff if x['n']==over and x['outcome']=='over-work-limit'];stops=[str(x['n'])+':'+x['outcome'] for x in ff if x['outcome'].startswith('NOT RUN')]
  fr=[tag,s['arm'],s['family'],fit,f[-1]['W']if f else None,f[-1]['C']if f else None,over,q[-1]['W']if q else None,','.join(stops)]
  front.append('\t'.join(str(x) if x is not None else '—' for x in fr))
(out/'FRONTIER.tsv').write_text('\n'.join(front)+'\n')
