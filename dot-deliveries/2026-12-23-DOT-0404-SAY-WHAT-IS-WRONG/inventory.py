"""Static diagnostic carrier census and observed old/new wording table; not an execution oracle."""
import pathlib,re,json,csv,collections
p=pathlib.Path('q0404');out=p/'delivery'
panel=[json.loads(l)for l in (p/'runs/final-panel.jsonl').open()]
reader=[json.loads(l)for l in (p/'runs/final-reader.jsonl').open()]
obs=[]
for a in panel:
 old=a['results'][0];new=a['results'][-1]
 if old['stderr']:obs.append((a['id'],a['observer'],old['stderr'].strip(),new['stderr'].strip(),old['exit'],new['exit'],a['input_bytes']))
for i in range(0,len(reader),2):
 a,b=reader[i:i+2]
 if a['stderr']:obs.append(('reader-'+a['id'],a['observer'],a['stderr'].strip(),b['stderr'].strip(),a['exit'],b['exit'],0))
# Observed distinct exact old diagnostics, one representative shortest input when known.
groups=collections.defaultdict(list)
for row in obs:groups[row[2]].append(row)
def score(m):
 if not m:return (0,0,0)
 wrong=not any(s in m for s in ('Stack overflow','missing member fixture_key','unknown B8 primitive','the walk of the admitted roots'))
 where=' at /'in m or 'at byte 'in m or 'argv['in m
 if 'Stack overflow'in m:where=False
 action=any(s in m for s in ('; use ','; supply ','; remove ','; check ','; choose ','; keep ','; inspect ','; name ','; connect ','; match ','; make ','; omit ','; correct ','; prim is'))
 # Explicit acceptable form is itself a repair instruction.
 action=action or ('expected ' in m and any(z in m for z in ('object','array','string','natural','elements',"':'","',' or","before-quote"))) or 'defines the label' in m or 'defines export b only' in m or 'no external interruption only' in m
 return (int(wrong),int(where),int(action))
with (out/'OBSERVED-MESSAGES.tsv').open('w')as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['example','observer','observations','old_exit','final_exit','old_wrong/where/action','final_wrong/where/action','old_stderr','final_stderr_or_repaired'])
 for m,rr in groups.items():
  a=min(rr,key=lambda a:a[-1]or 10**9);w.writerow([a[0],a[1],len(rr),a[4],a[5],'/'.join(map(str,score(m))),'/'.join(map(str,score(a[3]))) if a[3] else 'REPAIRED',m,a[3]])
# Source carrier inventory uses exact regular preimage line numbers, not guessed old source offsets.
# Includes ambiguous candidate sites in scope; dynamic string/exception origins and source-specific branches may not be reached.
patterns=re.compile(r'\b(?:fail|bad|error|at_error|supplied_error|argument_error|invalid_arg|failwith|prerr_endline|raise\s+\(?(?:Malformed|Failure|Invalid_argument)|Scan_error|Withheld|Unsettled)\b')
rows=[]
for src in sorted((p/'prepare/staged').glob('*.ml')):
 ls=src.read_text().splitlines()
 for n,line in enumerate(ls,1):
  if not patterns.search(line):continue
  if line.lstrip().startswith('(*'):continue
  snippet=(line.strip()+' '+(ls[n].strip() if n<len(ls) else ''))[:1500]
  candidates=re.findall(r'"(?:\\.|[^"\\])*"',snippet)
  matches=[]
  for candidate in candidates:
   # Only fixed meaningful anchors, not a full dataflow proof. Find observed message substring.
   z=candidate[1:-1].split('%')[0].strip()
   if len(z)>=10:
    matches.extend(a[0] for a in obs if z in a[2])
  rows.append([src.name,n,'POSSIBLE_REACH' if matches else 'NOT_REACHED_OR_DYNAMIC',','.join(sorted(set(matches))[:8]),snippet])
with (out/'SOURCE-MESSAGE-SITES.tsv').open('w')as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['regular_source_file','regular_line','standing','candidate_examples','source_context']);w.writerows(rows)
print('observed distinct',len(groups),'carrier candidates',len(rows),'possible reach',sum(x[2]=='POSSIBLE_REACH'for x in rows),'unreached or dynamic',sum(x[2]!='POSSIBLE_REACH'for x in rows))
print('old',collections.Counter(sum(score(m))for m in groups))
