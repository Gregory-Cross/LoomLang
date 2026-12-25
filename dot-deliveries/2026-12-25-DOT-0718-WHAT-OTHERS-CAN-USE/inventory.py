"""Source-level inventory: declaration signatures, not a kernel dependency audit."""
from pathlib import Path
import re,sys,json,collections
r=Path(sys.argv[1]); d=Path(sys.argv[2])
G={}
def group(key,kind,paths):
 for path in paths.split():
  f,*rng=path.split(':'); lo,hi=(map(int,rng[0].split('-')) if rng else (1,10**8))
  G.setdefault(f,[]).append((lo,hi,key,kind))
s='E3-shelf/Shelf/'; t='E4-shelf/Shelf4/'; e='E4/LoomE4/'
def paths(p,ws): return ' '.join(p+x for x in ws.split())
group('POLY','pure',paths(s,'Poly/MathInt.lean Poly/MathMod.lean'))
group('POLY','near',paths(s,'Poly/Certificates.lean:198-334 Poly/Certificates.lean:346-360 Poly/Certificates.lean:387-392'))
group('WALK','pure',paths(s,'Walk/WalkMath.lean'))
group('WALK','near',paths(s,'Walk/GraphMath.lean Walk/GraphOther.lean Walk/Trichotomy.lean Walk/Encoding.lean:8-82'))
group('TABLE','pure',paths(s,'Table/TableMath.lean Table/TableHistory.lean'))
group('PRIME','pure',paths(s,'Prime/Lucas.lean'))
group('PRIME','near',paths(s,'Prime/Arithmetic.lean:20-35 Prime/Tree.lean:114-122 Prime/Tree.lean:142-154'))
group('PELL','pure','E3/LoomE3/Programs/Pell.lean '+paths(s,'Pell/Period.lean'))
group('PELL','near',paths(s,'Pell/Least.lean:12-14'))
group('ROT','near',paths(s,'Planar/Rotation.lean'))
group('HAM','near',paths(s,'Code/Distance.lean'))
group('ROWS','pure',paths(t,'Rows/Math.lean Rows/Existence.lean'))
group('CLIQUE','pure',paths(t,'Graph/Math.lean Graph/Threshold.lean Graph/Textbook.lean'))
group('CLIQUE','near',paths(t,'Graph/FortyTwo.lean:5-20'))
group('SORT','pure',paths(t,'Network/Columns.lean Network/Zeros.lean Network/Search.lean Network/Rearranged.lean'))
group('CIRCUIT','pure',paths(t,'Circuits/Columns.lean'))
group('COUNT','pure',paths(t,'Count/Fields.lean Count/Mask.lean Count/Sieve.lean'))
group('COLOUR','pure',paths(t,'Colours/Meaning.lean Colours/Price/ColourMath.lean'))
group('REFUTE','pure',paths(t,'Refute/Meaning.lean'))
group('INEQ','pure',paths(t,'Inequalities/Math.lean'))
group('INEQ','near',paths(t,'Inequalities/Exists.lean:100-124'))
group('SQUARE','pure',paths(t,'Squares/Meaning.lean'))
group('PROTH','pure',paths(t,'Proth/Math.lean'))
group('WIDTH','near',paths(e,'Width.lean:6-144 Width.lean:179-283 Width.lean:294-363 Width.lean:372-395 DivisionRange.lean:10-108'))
group('WIDTH','near','E3/LoomE3/Width.lean:8-147')
group('DIGIT','near',paths(e,'LongProduct.lean LongDivision.lean Steps.lean'))
pat=re.compile(r'^\s*(?:private\s+|protected\s+)?(?:theorem|lemma)\s+([^\s({:]+)')
files=sorted(set(p for w in ['E3-shelf','E4-shelf','E4'] for p in (r/w).rglob('*.lean'))|{r/'E3/LoomE3/Width.lean',r/'E3/LoomE3/Programs/Pell.lean'})
rows=[]; module=[]; total=0
for p in files:
 rel=str(p.relative_to(r)); ls=p.read_text().splitlines(); decls=[]; selected=0
 for i,l in enumerate(ls):
  m=pat.match(l)
  if not m or l.startswith((' ','\t')): continue
  # source signature, up through :=; stop at next top-level declaration.
  a=[l.strip()]; j=i
  while ':=' not in ' '.join(a) and j+1<len(ls):
   j+=1
   if re.match(r'^(theorem|lemma|def|namespace|end|/[-])\b',ls[j]): break
   a.append(ls[j].strip())
  h=' '.join(a).split(':=',1)[0].strip(); h=re.sub(r'\s+',' ',h)
  total+=1
  matches=[(g,k) for lo,hi,g,k in G.get(rel,[]) if lo<=i+1<=hi]
  if not matches: continue
  g,k=matches[0]
  # types containing explicit language objects are not pure and need actual theorem extraction beyond trivial import.
  if re.search(r'\b(?:Value|Expr|Pair|Runs|Returns|Computes|Gives|Behaves|Outcome|Quote|PrimOp|program\.value|shelf\.value|divmodQuote|shlQuote|shrQuote|addLo|addHi|andLo|xorLo|mulLo|mulHi)\b',h):
   k='mixed'
  rows.append((rel,i+1,m.group(1),g,k,h));selected+=1
 module.append((rel,len(ls),sum(bool(pat.match(l)) and not l.startswith((' ','\t')) for l in ls),selected,','.join(g for _,_,g,_ in G.get(rel,[])) or 'not selected'))
(d/'MODULE-SCREEN.tsv').write_text('file\tlines\ttop-level theorem headers\tindexed\tgroup screen\n'+'\n'.join('\t'.join(map(str,v)) for v in module)+'\n')
# Split safely, group link by ID.
chunk=[];size=0;idx=1
for rec in rows:
 s='\t'.join(map(str,rec))+'\n'
 if size+len(s.encode())>65000:
  (d/f'STATEMENTS-{idx:02}.tsv').write_text('file\tline\tname\tgroup\tscreen-status\tstatement header (source, normalized)\n'+''.join(chunk));idx+=1;chunk=[];size=0
 chunk.append(s);size+=len(s.encode())
if chunk:(d/f'STATEMENTS-{idx:02}.tsv').write_text('file\tline\tname\tgroup\tscreen-status\tstatement header (source, normalized)\n'+''.join(chunk))
print(json.dumps({'modules':len(files),'top_headers':total,'indexed':len(rows),'by_group':dict(collections.Counter(r[3] for r in rows)),'by_status':dict(collections.Counter(r[4] for r in rows))},indent=2))
