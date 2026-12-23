import json,pathlib,hashlib
q=pathlib.Path('q0337');d=q/'delivery'
i=json.loads((q/'public-inputs.json').read_text())
for row in i['files']:
    b=(q/'inputs'/row['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256'] and len(b)==row['bytes']
print('verified',len(i['files']),'declared exact input blobs')
old=next((q/'inputs'/'dot-deliveries').glob('*0311*'))/'programs'/'hello.json'
doc=json.loads(old.read_text())
doc['batch']='record';doc['start']='tuple';doc['context']['program']='tuple';doc['context']['descriptors']['canonical']='K0';doc['context']['descriptors']['hash']='H0'
doc['grant']={'W':6,'C':2}
fun=doc['program']['definitions']['d'];fun['root']='pair';fun['sites']['pair']=['tuple',['read']]
doc['selection']=['d','pair',1]
def save(name,doc):
    (d/name).write_text(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n')
save('tuple.json',doc)
doc['start']='cut';doc['context']['program']='cut';doc['grant']['C']=1
save('cut.json',doc)
