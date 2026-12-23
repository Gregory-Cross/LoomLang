import pathlib,sys,json,importlib.util,hashlib
q=pathlib.Path(sys.argv[1]);d=q/'delivery';w=q/'work';p=w/'blind/00'
s=importlib.util.spec_from_file_location('diff',d/'record-diff.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
start=json.loads((p/'start.json').read_text());orig=(p/'reference.jsonl').read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
lines=orig.splitlines(keepends=True);a=lines[0];obj=json.loads(a)
cases=[
 ('identical',orig,'equal'),('no-LF',orig[:-1],'transport'),('middle-cut',orig[:len(a)//2],'transport'),
 ('broken-json',b'{\n'+b''.join(lines[1:]),'transport'),('wrong-key-order',json.dumps(dict(reversed(list(obj.items()))),separators=(',',':'),ensure_ascii=False).encode()+b'\n'+b''.join(lines[1:]),'encoding'),
 ('space',b' '+orig,'encoding'),('missing-line',b''.join(lines[1:]),'missing-right'),('duplicate-line',a+orig,'extra-right'),
 ('number-spelling',orig.replace(b'"committed_prefix_after":1',b'"committed_prefix_after":1.0',1),'field'),
 ('duplicate-key',a.replace(b'{',b'{"batch":"bad",',1)+b''.join(lines[1:]),'transport')]
out=[]
for name,z,want in cases:
 (w/'transport.left').write_bytes(orig);(w/'transport.right').write_bytes(z)
 got=m.compare(start,w/'transport.left',w/'transport.right')
 out.append(dict(case=name,expected=want,actual=got['category'],line=got.get('line'),byte=got.get('byte'),left_sha256=sha(orig),right_sha256=sha(z),match=got['category']==want))
(d/'TRANSPORT.json').write_text(json.dumps(out,indent=2)+'\n')
print(sum(x['match'] for x in out),len(out))
