import pathlib,re,sys
p=pathlib.Path(sys.argv[1]);n=0
for f in (p/'targeted-multipliers.log',p/'retry-multipliers.log'):
 if not f.exists():continue
 for l in f.read_text().splitlines():
  s=l.split()
  if len(s)<5 or s[2]!='EXACT':continue
  target,c=int(s[1]),int(s[3]);S={0,1};cc=0
  for tok in s[5:]:
   a,o,b,w=re.fullmatch(r'(\d+)([+-])(\d+):(\d+)',tok).groups()
   a,b,w=int(a),int(b),int(w);assert a in S and b in S
   z=a+b if o=='+' else max(a-b,0);assert z not in S and w==max(1,z.bit_length())
   S.add(z);cc+=w
  assert target in S and cc==c;n+=1
print('replay exact witnesses',n)
