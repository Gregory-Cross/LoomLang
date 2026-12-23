import json,csv,re,difflib,pathlib
p=next(pathlib.Path('../inputs/cloud-deliveries').glob('*/rules/RULES.md'))
lines=[]
for l in p.read_text().splitlines():
 if not re.match(r'^\| L\d+\.\d+ \|',l):continue
 a=[x.strip() for x in l.strip('|').split('|')]; 
 if len(a)>=4:lines.append((a[0],a[1],a[2],a[3]))
reasons={'WORD','SOURCE','OTHER','BOUND','FRAME','INSIDE','GUARD','JUDGE','FILES','PAST'}
def norm(s):
 return re.sub(r'\s+',' ',s.strip()).replace('\\|','|')
sample=json.load(open('SAMPLE.json'))['sample']
D={int(r['id']):r for r in csv.DictReader(open('DECISIONS.tsv'),delimiter='\t')}
with open('COMPARE-SAMPLE.tsv','w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['id','source-line','own','match','author-id','author-class','author-text'])
 for r in sample:
  s=norm(r['text']);exact=[x for x in lines if norm(x[1])==s]
  if len(exact)==1:y=exact[0];match='exact'
  elif len(exact)>1:y=exact[0];match='ambiguous exact'
  else:
   partial=[x for x in lines if s in norm(x[1]) or norm(x[1]) in s]
   if len(partial)==1:y=partial[0];match='contained'
   else:
    y=max(lines,key=lambda x:difflib.SequenceMatcher(None,s,norm(x[1])).ratio())
    ratio=difflib.SequenceMatcher(None,s,norm(y[1])).ratio()
    match=f'near {ratio:.2f}' if ratio>.75 else 'not matched'
    if ratio<=.75:y=('','','','')
  cls=y[2] if y[2] in reasons else ('tested' if y[2] else 'absent')
  w.writerow([r['id'],r['line'],D[r['id']]['disposition'],match,y[0],cls,y[1]])
