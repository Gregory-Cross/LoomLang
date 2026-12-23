"""Freeze output-only C faults in explicitly reviewed serializer sections. No ownership/admission changes."""
import collections,re,hashlib,json,sys
from pathlib import Path
base=Path(sys.argv[1]);out=Path(sys.argv[2]);root=base/'compiler/m2/runtime'
sections={'a1_records.c':[(100,683),(739,810),(811,825),(843,852),(890,956)],'a1_case.h':[(5,35)],'a1_order.h':[(2,35)],'a1_analysis.h':[(5,104)]}
groups=collections.defaultdict(list)
for path,ranges in sections.items():
 text=(root/path).read_text();func='?';off=0
 for i,line in enumerate(text.splitlines(keepends=True),1):
  match=re.search(r'^(?:static\s+)?(?:void|bool|m1_status|const char \*)\s*(\w+)\s*\(',line)
  if match:func=match[1]
  if any(a<=i<=b for a,b in ranges):
   for call in re.finditer(r'\bP\("((?:\\.|[^"\\])*)"\)',line):
    key=re.search(r'\\"([A-Za-z_][A-Za-z_0-9-]{3,})\\":',call[1])
    if key:
     old=key[1];start=off+call.start(1)+key.start(1);assert text[start:start+len(old)]==old
     groups[(path,func)].append((i,start,old,line.strip()))
  off+=len(line)
# Stratified round robin: each semantic writer function gets one field before second;
# skip legacy reader-only tail beyond projection and report path where not selected.
selected=[];order=list(groups);i=0
while len(selected)<150:
 changed=False
 for path,func in order:
  rows=groups[path,func]
  if i<len(rows):
   selected.append((path,func,*rows[i]));changed=True
   if len(selected)==150:break
 if not changed:raise ValueError('too few')
 i+=1
rows=[]
def marker(i,n):return 'z'+str(i).zfill(n-1)
for i,(path,func,line,start,old,source) in enumerate(selected,1):
 text=(root/path).read_text();new=marker(i,len(old));assert len(old)==len(new) and new not in text
 rows.append(dict(id=f'K{i:03d}',file='compiler/m2/runtime/'+path,line=line,offset=start,old=old,new=new,kind='pure-record-key',function=func,reason=f'{func} serializes the wrong {old} field at this single output position',source=source,base_sha256=hashlib.sha256(text.encode()).hexdigest(),mutated_sha256=hashlib.sha256((text[:start]+new+text[start+len(old):]).encode()).hexdigest()))
# Additional arithmetic/display-only variants. Search exact unique snippet with source line anchor.
nums=[('N01','integer','do { text[--i] = (char)(\'0\' + n % 10); n /= 10; } while (n);',"do { text[--i] = (char)('0' + n % 9); n /= 10; } while (n);",'wrong displayed decimal digit, unchanged loop or buffer allocation'),
('N02','pair','P("[");',None,'skip placeholder'),
('N03','amount','P("["); N(q.w); P(","); if (unknown) P("null"); else N(q.c); P("]");','P("["); N(q.c); P(","); if (unknown) P("null"); else N(q.c); P("]");','wrong displayed work in pair, no live account change'),
('N04','a1_bit','P("{\\"digit\\":"); N(v);','P("{\\"digit\\":"); N(1u-v);','wrong displayed digit only'),
('N05','a1_bit','P(",\\"index\\":"); N(i); P(",\\"position\\":"); N(pos);','P(",\\"index\\":"); N(i+1); P(",\\"position\\":"); N(pos);','wrong displayed digit position only'),
('N06','price','P("{\\"R\\":"); N(q.R);','P("{\\"R\\":"); N(q.R+1);','displayed result reservation +1'),
('N07','price','P(",\\"T\\":"); N(q.T);','P(",\\"T\\":"); N(q.T+1);','displayed temporary work term +1'),
('N08','price','P(",\\"left_width\\":"); N(q.a);','P(",\\"left_width\\":"); N(q.a+1);','displayed left width +1'),
('N09','price','P(",\\"p\\":"); N(q.p);','P(",\\"p\\":"); N(q.p+1);','displayed price metadata p +1'),
('N10','price','P(",\\"right_width\\":"); N(q.b);','P(",\\"right_width\\":"); N(q.b+1);','displayed right width +1'),
('N11','price','P(",\\"work\\":"); N(q.w);','P(",\\"work\\":"); N(q.w+1);','displayed work quote +1'),
('N12','a1_record','P(",\\"committed_prefix_after\\":"); N(r->prefix+ok);','P(",\\"committed_prefix_after\\":"); N(r->prefix+ok+1);','displayed committed-event prefix +1'),
('N13','a1_record','P(",\\"event_debit\\":"); amount(l,debit,false);','P(",\\"event_debit\\":"); amount(l,(pair_t){0},false);','zero displayed event debit only'),
('N14','a1_project','P(",\\"selected_debit\\":"); amount(l,r->sample_cost,false);','P(",\\"selected_debit\\":"); amount(l,(pair_t){r->sample_cost.c,r->sample_cost.w},false);','swap displayed linked sample axes only'),
('N15','pair','put(l,"["); integer(l,w); put(l,","); integer(l,c); put(l,"]");','put(l,"["); integer(l,c); put(l,","); integer(l,w); put(l,"]");','swap displayed pair coordinates only')]
text=(root/'a1_records.c').read_text()
for id,func,old,new,reason in nums:
 if new is None:continue
 if text.count(old)!=1:raise ValueError((id,text.count(old),old))
 start=text.index(old);line=text.count('\n',0,start)+1
 rows.append(dict(id=id,file='compiler/m2/runtime/a1_records.c',line=line,offset=start,old=old,new=new,kind='pure-record-number',function=func,reason=reason,source=old,base_sha256=hashlib.sha256(text.encode()).hexdigest(),mutated_sha256=hashlib.sha256((text[:start]+new+text[start+len(old):]).encode()).hexdigest()))
# Unique source positions and unique edited bytes for each individual source.
assert len({(r['file'],r['offset']) for r in rows})==len(rows)
assert len({r['mutated_sha256'] for r in rows})==len(rows)
(out/'FAULTS.json').write_text(json.dumps(rows,indent=2)+'\n')
print('frozen source variants',len(rows),'key variants',len(selected),'groups',len(groups))
