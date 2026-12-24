"""Generate ten scratch C texts for blind relation reader. Publish only digests/recipes."""
import sys,pathlib,json,hashlib,re
q=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(q/'inputs/compiler/m2/machine'));import a1_emit
import reader
h=lambda b:hashlib.sha256(b).hexdigest();out=q/'blind';out.mkdir(exist_ok=True);items=[]
for p in sorted((q/'inputs/compiler/m2/editions/E3/tests/documents').glob('*.json')):
 try:
  raw=p.read_bytes()[:-1];d=json.loads(raw);b=a1_emit.emit(raw,'production')[0];m=reader.read(b,d)
 except Exception:continue
 if len(b)>15000 or b'goto stop;' not in b or b',false)) return' not in b:continue
 i=len(items);fault=None;z=b
 if i==1:z=b.replace(b'goto stop;',b'goto body;',1);fault='first stop target replaced by body'
 if i==3:z=b.replace(b',false)) return',b',true)) return',1);fault='first release flag false to true'
 if i==6:z=b.replace(b'goto stop;',b'gotostop;',1);fault='delete first goto separating space'
 if i==8:z=b.replace(b',ENTRY,',b',LITERAL,',1);fault='entry opcode replacement'
 assert z!=b if fault else z==b
 (out/f'text-{i:02}.c').write_bytes(z);items.append(dict(text=f'text-{i:02}.c',source=p.name,base_sha=h(b),presented_sha=h(z),fault=fault))
 if len(items)==10:break
assert len(items)==10
(q/'blind-truth.json').write_text(json.dumps(items,indent=2)+'\n')
print('10 blind specimens',sum(x['fault'] is not None for x in items))
