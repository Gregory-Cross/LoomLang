from pathlib import Path
import csv,re,collections
src=Path('../inputs/docs/design/DESIGN.md').read_text().splitlines()
rows=[]
for ln in Path('map.tsv').read_text().splitlines():
 v=ln.split('\t');assert len(v)==4,v
 a=int(v.pop(0));rows.append((a,*v))
assert len(rows)==len(set(r[0] for r in rows))
assert sorted(rows)==rows
chapter='0';sects={}
for i,t in enumerate(src,1):
 m=re.match(r'## (\d+)\.',t)
 if m:chapter=m[1]
 sects[i]=chapter
with open('TABLE.tsv','w') as out:
 w=csv.writer(out,delimiter='\t',lineterminator='\n');w.writerow(['id','chapter','DESIGN_line_start','DESIGN_line_end','standing','EDITION_lines','comparison_INFERENCE','SOURCE_opening'])
 for j,(a,s,e,n) in enumerate(rows):
  b=rows[j+1][0]-1 if j+1<len(rows) else len(src)
  w.writerow([f'D{j+1:03}',sects[a],a,b,s,e,n,src[a-1][:115].replace('\t',' ')])
print(len(rows),len(src),collections.Counter(r[1] for r in rows))
