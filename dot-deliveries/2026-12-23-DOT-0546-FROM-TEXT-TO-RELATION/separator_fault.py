"""One known token-boundary separating control, never compiled."""
import json,corpus,read_root,source_bind
r=corpus.root;n='Gap21-of-the-edition'
raw=(r/'compiler/m2/editions/E3/tests/documents'/(n+'.json')).read_bytes()[:-1]
t=corpus.a1_emit.emit(raw,'production')[0];t=t.decode() if isinstance(t,bytes) else t
z=t.replace('goto stop;','gotostop;',1);assert z!=t
v=read_root.parse(z)
print(json.dumps(dict(base=corpus.h(t.encode()),mutant=corpus.h(z.encode()),structural=True,subject_match=source_bind.check(json.loads(raw),v),changed='goto stop; -> gotostop;',meaning='invalid C statement token boundary, not checked by flattening'),indent=2))
