import pathlib,sys,json,hashlib
p=pathlib.Path(sys.argv[1]); inputs=json.loads((p/'delivery'/'INPUT_BINDINGS.json').read_text())
for x in inputs['files']:
    b=(p/'inputs'/x['path']).read_bytes(); h=hashlib.sha256(b).hexdigest()
    assert h==x['sha256'] and len(b)==x['bytes']; print(x['commit'],h,len(b),x['path'])
print(len(inputs['files']),'verified exactly')
