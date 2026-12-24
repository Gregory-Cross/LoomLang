import census,calls,json
q=census.q;out=[]
for d in json.loads((q/'delivery/STARTS.json').read_bytes()):
 lines,h=census.capture(d);orig=('\n'.join(lines)+'\n').encode();assert orig==(q/'texts'/f"{d['start']}.c").read_bytes()
 i=next(i for i,l in enumerate(lines) if l.startswith('static const image program='));l=lines[i]
 ss=[m for m in census.TOKEN.finditer(l) if m.lastgroup=='string'];vocab=set(m.group() for x in lines for m in census.TOKEN.finditer(x)if m.lastgroup=='string')
 n=0;yes=0
 for ix in [2,3]:
  m=ss[ix]
  for token in vocab-{m.group()}:
   z=lines.copy();z[i]=l[:m.start()]+token+l[m.end():];v=('\n'.join(z)+'\n').encode();n+=1
   try:calls.print_image_names(v,h['defs'][0].name,h['defs'][0].parameters[0]);yes+=1
   except ValueError:pass
 out.append(dict(start=d['start'],cases=n,refused=n-yes,accepted=yes,healthy=True))
print(json.dumps(out,indent=2))
