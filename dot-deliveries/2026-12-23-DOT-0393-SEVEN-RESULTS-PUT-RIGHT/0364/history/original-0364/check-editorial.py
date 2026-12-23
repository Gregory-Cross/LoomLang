import json,pathlib,hashlib,re
root=pathlib.Path(__file__).resolve().parent.parent
data=json.load(open(root/'public-inputs.json'))
for item in data['files']:
 b=(root/'inputs'/item['path']).read_bytes()
 assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256'], item['path']
print('21/21 input size/digest matches')
p=root/'delivery/NEIGHBOURS.md'
s=p.read_text();n=len(s.splitlines())
assert n<=70,n
heads=re.findall(r'^## [1-7]\. .+',s,re.M);assert len(heads)==7
refs=dict(re.findall(r'^\[([^]]+)\]: (https://\S+)$',s,re.M))
uses=re.findall(r'\[[^]\n]+\]\[([^]\n]+)\]',s)
assert set(uses)==set(refs), (set(uses)-set(refs),set(refs)-set(uses))
for a in ['READER-PROGRAMMER.md','READER-SCEPTIC.md','NEIGHBOURS-DRAFT.md']:
 b=(root/'delivery'/a).read_bytes()
 print(a,hashlib.sha256(b).hexdigest())
print('seven neighbour headings; page lines',n,'reference definitions',len(refs),'link occurrences',len(uses))
print('page SHA256',hashlib.sha256(p.read_bytes()).hexdigest())
