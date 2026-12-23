import json,re,pathlib,sys
q=pathlib.Path(sys.argv[1]);out=q/'delivery';src=next((q/'inputs/dot-deliveries').glob('*0430*'))/'page';S=json.loads((out/'minimum-set/expected.json').read_text())
records=[]
for x in S:
 for r in x['records']:
  for l in (out/'minimum-set/records'/r['file']).read_text().splitlines():
   a=json.loads(l);records.append((x['document'],r['policy'],r['observer'],a,l))
ops=('mul','divmod','shl','shr','and','or','xor')
terms=('WorkCheck','PairCheck','WorkHold','SizePass','ConstructionCheck','FullHold','Stage','Commit','HostStop','Release','digit_ranges','natural_stages','slot_origins','work_certificate','width_evidence','header_size','canonical_zero','selected_debit','deficits','formation','interruption','wrong-kind','divmod.funded','divmod.short','divmod.zero','binary_digits','operand_headers','price','B14')
lines=[]
for fn in ('EDITION.md','MEMBERS.md','DIVISION-PRICE.md'):
 for i,s in enumerate((src/fn).read_text().splitlines(),1):
  if not s.strip():continue
  parts=[s] if s.strip().startswith(('|','#',chr(96)*3)) else re.split(r'(?<=[.!?])\s+(?=[A-Z“*])',s)
  for j,t in enumerate(parts,1):
   target=[w for w in terms if w in t]; opnames=[o for o in ops if re.search(r'(?<![\w.])'+o+r'(?:\.[a-z-]+)?(?!\w)',t) and (o not in ('and','or') or chr(96)+o in t)]
   standing=any(w in t.lower() for w in ('proposed','owner','build','freeze','image','source','theorem','proof','arbitrary','every','all ','without','no comparison','qualification'))
   matches=[]
   for name,pol,obs,a,l in records:
    if target and all(z in l for z in target) and (not opnames or a.get('event') in opnames):
     key=(name,pol,obs,a.get('site','projection'))
     if key not in matches:matches.append(key)
   status='EXAMPLE_ONLY' if matches else 'NO SELECTED WITNESS'
   reason='Literal field/phase reachability, not proof of prose.' if matches else 'No selected record jointly contains named tokens; prose, structural or semantic check not inferred.'
   if standing:reason+=' Standing/general statement needs separate proof/review.'
   lines.append(dict(page=fn,line=i,sentence=j,text=t,status=status,example=matches[:2],reason=reason))
(out/'MINIMUM-SENTENCES.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in lines))
print('sentence/row units',len(lines),'examples',sum(x['status']=='EXAMPLE_ONLY'for x in lines))
