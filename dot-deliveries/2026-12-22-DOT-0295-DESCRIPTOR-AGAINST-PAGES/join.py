import csv,pathlib,sys,collections,json
O=pathlib.Path(__file__).resolve().parent; B=pathlib.Path(sys.argv[1])
def read(p):return list(csv.DictReader(p.open(),delimiter='\t'))
R=[r for p in sorted(O.glob('descriptor-*.tsv')) for r in read(p)]
S=read(B/'descriptor-to-pages.tsv')
assert len(R)==len(S)==1237
A={r['JSON Pointer']:r for r in R};C={r['json_pointer']:r for r in S}
assert A.keys()==C.keys()
def norm(s):return {'NONE-full':'PARTIAL'}.get(s,s)
def write(p,header,rows):
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(header);w.writerows(rows)
cnt=collections.Counter();dif=[]
for k,r in A.items():
 s=C[k]; x=norm(r['INFERENCE disposition']); y=norm(s['classification'])
 cnt[(x,y)]+=1
 if x!=y:dif.append([k,x,y,r['SOURCE reference'],s['page_lines'],r['INFERENCE notes'],s['note']])
print('Descriptor status cross table:',sorted(cnt.items()),'differences',len(dif))
for offset in range(0,len(dif),300):write(O/f'leaf-differences-{offset+1:04d}.tsv',['path','reader1','reader2','reader1 references','reader2 references','reader1 notes','reader2 notes'],dif[offset:offset+300])
# Compare reverse exact units; coordinate keys can be different ordinal spelling for table rows.
R=read(O/'edition-sentences.tsv');S=read(B/'pages-to-descriptor.tsv')
assert len(R)==len(S)==425
A={r['SOURCE whole sentence or table row']:r for r in R};C={r['source_sentence_or_table']:r for r in S}
print('Duplicate text units:',425-len(A),425-len(C))
print('Reverse exact unit text match',len(A.keys()&C.keys()),'out of',425)
cnt=collections.Counter();dif=[]
# Tables are paired in source order; still distinguish segmentation differences.
for a,b in zip(R,S):
 if a['SOURCE whole sentence or table row']!=b['source_sentence_or_table']:
  print('Different unit segmentation:',a['EDITION line.ordinal'],b['EDITION_line_clause'])
 x=norm(a['INFERENCE disposition']);y=norm(b['status']);cnt[(x,y)]+=1
 if x!=y or a['SOURCE whole sentence or table row']!=b['source_sentence_or_table']:
  dif.append([a['EDITION line.ordinal'],b['EDITION_line_clause'],x,y,a['Descriptor path(s)'],b['descriptor_paths'],a['SOURCE whole sentence or table row'],b['source_sentence_or_table']])
print('Reverse status cross table:',sorted(cnt.items()),'differences',len(dif))
write(O/'sentence-differences.tsv',['reader1 unit','reader2 unit','reader1','reader2','reader1 paths','reader2 paths','reader1 text','reader2 text'],dif)
# Preserve independent tables unmodified in content, split into file chunks.
for chunk in range(0,len(S),200):
 write(O/f'blind-reverse-{chunk+1:04d}.tsv',list(S[0]),[list(r.values()) for r in S[chunk:chunk+200]])
FR=read(B/'descriptor-to-pages.tsv')
for chunk in range(0,len(FR),150):
 write(O/f'blind-descriptor-{chunk+1:04d}.tsv',list(FR[0]),[list(r.values()) for r in FR[chunk:chunk+150]])
