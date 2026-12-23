"""Independent reader's proposed ticket substitution, exact page example."""
import pathlib,sys,re,json,hashlib
from checker import check,Fault,canon
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);src=next((root/'inputs/dot-deliveries').glob('*0406*'))
sys.path.insert(0,str(src));import corrected
page=(root/'inputs/compiler/m2/editions/E3/EDITION.md').read_text()
d=json.loads(re.findall(r'~~~json\n(.*?)\n~~~',page,re.S)[-4])
raw=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
rc,b=corrected.evaluate(raw,'ordinary')
rows=[json.loads(x) for x in b.splitlines()]
assert rc==0 and len(rows)==10
assert rows[8]['source']['operands'][0]['paid_event']['commit_ordinal']==4
assert rows[7]['terminal']['commit']['commit_ordinal']==7
rows[8]['source']['operands'][0]['paid_event']=rows[7]['terminal']['commit']
z=b''.join(map(canon,rows))
def trycheck(x):
    try:check(d,'ordinary',x);return 'PASS_LOCAL'
    except Fault as e:return str(e)
for name,x in [('original',b),('wrong-ticket',z),('missing-projection',b''.join(b.splitlines(keepends=True)[:-1])),('missing-LF',b[:-1])]:
    print(json.dumps(dict(kind=name,result=trycheck(x),sha256=hashlib.sha256(x).hexdigest())))
(out/'BLIND-EXAMPLE-original.jsonl').write_bytes(b)
(out/'BLIND-EXAMPLE-wrong-ticket.jsonl').write_bytes(z)
(out/'BLIND-EXAMPLE-start.json').write_bytes(raw+b'\n')
