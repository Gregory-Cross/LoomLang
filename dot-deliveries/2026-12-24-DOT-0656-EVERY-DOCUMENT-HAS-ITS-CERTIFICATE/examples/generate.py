import pathlib,json,hashlib,runpy
root=pathlib.Path('q0656')
manifest=json.loads((root/'public-inputs.json').read_text())
def collect(x):
    if isinstance(x,list):
        for item in x: yield from collect(item)
    elif isinstance(x,dict):
        if 'path' in x and 'sha256' in x: yield x
        else:
            for v in x.values(): yield from collect(v)
by={x['path']:x['sha256'] for x in collect(manifest)}
def verify(rel):
    p=root/'inputs'/rel
    actual=hashlib.sha256(p.read_bytes()).hexdigest()
    assert actual==by[rel],(rel,actual,by[rel])
    return p
adapter=verify('examples/run.py')
cats=json.loads(verify('examples/catalogue.json').read_text())
ns=runpy.run_path(str(adapter),run_name='bound_shelf_adapter')
work=pathlib.Path((root/'workpath').read_text().strip())/'src/reference/lean/E4'
cases=[('01-add-and-budget','input-1.json',5),('02-larger-number','input-1.json',6),('03-recursive-sum','input-2.json',6)]
src=[]
records=[]
for i,(name,inp,value) in enumerate(cases,1):
    row=next(r for r in cats if r['name']==name)
    t=json.loads(verify(f'examples/{name}/program.json').read_text())
    x=json.loads(verify(f'examples/{name}/{inp}').read_text())
    doc,b,claim=ns['make_start'](t,row['kind'],x)
    assert claim is None
    (root/'file-assist'/f'start{i}.json').write_bytes(b)
    # Fixed actual bytes as ASCII JSON string. Kernel UTF8 encoding gives
    # exactly the adapter byte sequence (no trailing newline).
    assert b.isascii()
    literal=json.dumps(b.decode('ascii'))
    src.append(f'def bytes{i} : ByteArray := ({literal} : String).toUTF8')
    src.append(f'theorem example{i} : project bytes{i} = some {value} := by rfl')
    src.append(f'theorem file{i} : FileReturns bytes{i} {value} := file_of_project example{i}')
    src.append(f'#print axioms file{i}')
    records.append(dict(name=name,input=inp,value=value,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
(root/'file-assist'/'STARTS.json').write_text(json.dumps(records,indent=2)+'\n')
header=(root/'file-assist'/'header.txt').read_text()
(work/'FileExamples656.lean').write_text(header+'\n'+'\n\n'.join(src)+'\n\nend LoomE4.FileExamples656\n')
