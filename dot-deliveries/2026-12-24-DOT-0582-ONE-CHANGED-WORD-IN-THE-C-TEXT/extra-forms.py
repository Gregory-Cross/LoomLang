import census,json,pathlib,hashlib
q=census.q
for ed in [3,4]:
 for name in ['an-analysis-in-one-site-at-both-places-of-a-prim','report-uncovered-analysis']:
  p=q/'tree/compiler/m2/editions/E3/tests/documents'/f'{name}.json';d=json.loads(p.read_bytes());d['context']['descriptors']['profile']='a3b-pair' if ed==3 else 'a4-pair'
  lines,h=census.capture(d);t=('\n'.join(lines)+'\n').encode();row=dict(ed=ed,name=name,text_sha=hashlib.sha256(t).hexdigest(),text_bytes=len(t),active_check=bool(h.get('rows')),first='first'in h)
  if 'first'in h:
   line=h['first'][0];nums=set(m.group()for x in lines for m in census.TOKEN.finditer(x)if m.lastgroup=='number');n=0;rejected=0
   for m in census.TOKEN.finditer(line):
    if m.lastgroup!='number':continue
    for token in nums-{m.group()}:
     n+=1;new=line[:m.start()]+token+line[m.end():];rejected+=census.check(h,('first',),0,new)!='accepted'
   row.update(first_cases=n,first_refused=rejected)
  print(json.dumps(row),flush=True)
