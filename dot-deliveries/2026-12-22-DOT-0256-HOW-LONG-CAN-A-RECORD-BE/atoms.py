"""List exact source literal atom lengths for the closed ordinary printer set.
Static scanner; does NOT execute C or Python from the repository."""
import pathlib,re,csv,ast,json
p=pathlib.Path(__file__).parent
paths=['a1_records.c','a1_analysis.h','a1_case.h','a1_order.h','live.c','a1.h']
# C strings used here contain ASCII bytes and C hex escapes, all pointwise
# supported by Python literal lexer for these specific source strings.
token=re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[A-Za-z_][A-Za-z_0-9]*|[^\s]')
rows=[]
for name in paths:
 f=p.parent/'inputs/compiler/m2/runtime'/name;s=f.read_text()
 ts=[(m.group(),s.count('\n',0,m.start())+1) for m in token.finditer(s) if not m.group().startswith(('//','/*'))]
 for i,(t,line) in enumerate(ts):
  if t not in {'P','S','put','string','append','text','quoted','fprintf'} or i+1==len(ts) or ts[i+1][0]!='(':continue
  # Find the call's lexical arguments; string constants passed inside other
  # calls aren't counted as printer atoms. Label conditionals as alternatives.
  depth=0;args=[];cur=[]
  for u,l in ts[i+1:]:
   if u=='(':
    depth+=1
    if depth>1:cur.append((u,l))
   elif u==')':
    depth-=1
    if not depth:
     args.append(cur);break
    cur.append((u,l))
   elif u==',' and depth==1:args.append(cur);cur=[]
   else:cur.append((u,l))
  else:continue
  j=0 if t in ('P','S') else 1
  if j>=len(args):continue
  a=args[j]
  if not a:continue
  if len(a)==1 and a[0][0].startswith('"'):typ='format literal; not rendered length' if t=='fprintf' else 'literal'
  elif any(v=='?' for v,l in a):typ='conditional candidate; not additive'
  else:continue
  for v,l in a:
   if not v.startswith('"'):continue
   val=ast.literal_eval(v)
   b=val.encode('latin1') if all(ord(c)<256 for c in val) else val.encode('utf-8')
   if t in ('S','string','quoted'):
    # printable strings used as atoms; E3 ordinary strings only.
    b=json.dumps(val,ensure_ascii=False,separators=(',',':')).encode()
   rows.append(dict(file='compiler/m2/runtime/'+name,line=l,emitter=t,classification=typ,source_token=v,bytes=len(b)))
with (p/'FIXED-ATOMS.tsv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['file','line','emitter','classification','source_token','bytes'],delimiter='\t')
 w.writeheader();w.writerows(rows)
print('static fixed atom rows',len(rows),'literal rows',sum(x['classification']=='literal' for x in rows))
