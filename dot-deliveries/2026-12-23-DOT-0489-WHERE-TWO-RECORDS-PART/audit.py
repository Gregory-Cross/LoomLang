import sys,pathlib,importlib.util,gzip,json,collections,re
q=pathlib.Path(sys.argv[1]);d=q/'delivery';p=q/'inputs/compiler/m2/editions/E3'
s=importlib.util.spec_from_file_location('diff',d/'record-diff.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
page=(p/'EDITION.md').read_text();h=page.split('## E3-h')[1].split('SOURCE · Example')[0]
# Check every explicitly extracted field has a lexical witness in the operative E3-h text.
def mentions(k,src):return re.search(r'(?<![a-zA-Z_])'+re.escape(k)+r'(?![a-zA-Z_])',src) is not None
rows=[];fields=m.H|m.B|m.C|m.D|m.E
for k in sorted(fields):
 sections=m.section({},(k,));hits=[str(i+1) for i,line in enumerate(page.splitlines()) if mentions(k,line) and i+1>=87]
 rows.append([k,sections,','.join(hits)])
with (d/'MEMBERS.tsv').open('w') as f:
 f.write('member\tsections\tpage_lexical_witness_lines\n')
 for row in rows:f.write('\t'.join(row)+'\n')
observed=collections.Counter();unknown=collections.Counter();docs=0;lines=0
with gzip.open(p/'tests/records.jsonl.gz','rt') as f:
 for l in f:
  name,obs,record=json.loads(l);docs+=1
  for line in record.split('\n'):
   if not line:continue
   row=json.loads(line);lines+=1
   def rec(x,pp=()):
    if isinstance(x,dict):
     for k,v in x.items():
      pp2=pp+(k,);observed[k]+=1
      if k not in fields and not any(z in pp for z in ('choices','head_coverage')):unknown[k]+=1
      rec(v,pp2)
    elif isinstance(x,list):
     for i,v in enumerate(x):rec(v,pp+(i,))
   rec(row)
print('map',len(fields),'H explicitly mapped',len(m.H),'H lexical hits',sum(mentions(k,h) for k in m.H),'H missing lexical',[k for k in sorted(m.H) if not mentions(k,h)])
print('record streams',docs,'lines',lines,'distinct observed keys',len(observed),'unmapped',dict(unknown))
(d/'MEMBER-AUDIT.json').write_text(json.dumps({'fields':len(fields),'h_list':len(m.H),'h_lexical_hits':sum(mentions(k,h) for k in m.H),'h_missing_lexical':[k for k in sorted(m.H) if not mentions(k,h)],'streams':docs,'lines':lines,'observed_keys':len(observed),'unmapped':dict(unknown)},indent=2)+'\n')
