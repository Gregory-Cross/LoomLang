import sys,pathlib,hashlib,json,subprocess
from importlib.util import spec_from_file_location,module_from_spec
root=pathlib.Path('q0400-reader')
out=pathlib.Path('q0400-reader-r2')
s=spec_from_file_location('original_reader',root/'read.py')
reader=module_from_spec(s);s.loader.exec_module(reader)
p=pathlib.Path('q0400/delivery')
m=reader.load('explicit',p/'0374/notation.py')
n=reader.load('alternative',p/'0379/notation.py')
def digest(b): return hashlib.sha256(b).hexdigest()
for i in range(10):
    g=json.loads((root/f'graph{i}.json').read_text())
    assert reader.exact(g,reader.graph(i))
    for name,encode,decode in [('explicit',m.inverse,lambda t:m.parse(t,graph_only=True)[0]),('compact',n.emit_compact,n.parse_compact),('nested',n.emit_nested,n.parse_nested)]:
        t=encode(g)
        b=t.encode()
        old=(root/f'{i}-{name}.txt').read_bytes()
        same=reader.exact(g,decode(t))
        print(i,name,'typed+order',same,'bytes',old==b,digest(b))
        assert same and old==b
        (out/f'{i}-{name}.txt').write_bytes(b)
g=reader.graph(0)
hashes=[]
for i in range(2):
    if i:
        for df in g['definitions'].values():df['sites']=dict(reversed(list(df['sites'].items())))
    source=out/f'map{i}.txt'
    graph=out/f'map{i}.json'
    mapping=out/f'map{i}-mapping.json'
    source.write_bytes(m.inverse(g).encode())
    r=subprocess.run([sys.executable,'-B',str(p/'0374/notation.py'),'translate',str(source),str(graph),str(mapping),'--graph-only'],capture_output=True,timeout=10)
    assert not r.returncode,(r.returncode,r.stderr)
    mp=json.loads(mapping.read_bytes())
    sha=digest(graph.read_bytes());src=digest(source.read_bytes())
    print(i,'map',mp['graph_sha256']==sha,mp['source_sha256']==src,sha,src)
    assert reader.exact(g,json.loads(graph.read_bytes()))
    assert mp['graph_sha256']==sha and mp['source_sha256']==src
    hashes.append(sha)
assert hashes[0]!=hashes[1]
print('30/30 + 2/2 map SOURCE_BINDING PASS')
