from pathlib import Path
import copy, json, sys, re, hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path('q0449/delivery').resolve()))
import checker
source=Path('q0449/inputs/dot-deliveries/2026-12-23-DOT-0438-ONE-COMPILED-PROGRAM-CERTIFIED')
binding_path=source/'OUTPUT_BINDINGS.json'
print("bindings",hashlib.sha256(binding_path.read_bytes()).hexdigest())
examples=source/'EXAMPLES'
doc=json.loads((examples/'leaf.json').read_bytes())
raw=(examples/'leaf.c').read_bytes()
# Predicted before running: accept the original and pure horizontal-gap
# multiplicity variants, reject all token/spelling changes. The malformed
# scope/admission start will still accept because no admission check is claimed.
variants={
  "original":(doc,raw,True),
  "include tabs":(doc,raw.replace(b'#include ',b'#include\t\t ',1),True),
  "macro horizontal tabs":(doc,raw.replace(b'static __attribute__',b'static \t\t__attribute__',1),True),
  "multiple space/tab":(doc,raw.replace(b'return &program;',b'return \t   &program;',1),True),
  "changed punctuation":(doc,raw.replace(b'i-->0',b'i-- >0',1),False),
  "string gap changed":(doc,raw.replace(b'empty root',b'empty  root',1),False),
  "include line splice":(doc,raw.replace(b'#include ',b'#include \\\n',1),False),
  "trigraph splice":(doc,raw.replace(b'#include ',b'#include ??/\n',1),False),
  "inserted comment":(doc,raw.replace(b'return &program;',b'return /**/ &program;',1),False),
  "added macro":(doc,b'#define LOCAL LITERAL\n'+raw,False),
  "changed token":(doc,raw.replace(b'LOCAL',b'LITERAL',1),False),
  "line endings":(doc,raw.replace(b'\n',b'\r\n'),False),
}
bad=copy.deepcopy(doc);bad['offered']=['missing'];bad['context']['scope']='NONEXISTENT_SCOPE'
variants['admission-negative boundary']=(bad,raw,True)
Path('q0449/reader/admission-negative.json').write_text(json.dumps(bad,indent=2)+'\n')
Path('q0449/reader/leaf.c').write_bytes(raw)
for label,(d,c,want) in variants.items():
    ok,reason=checker.check(d,c)
    print(json.dumps(dict(label=label,expected=want,actual=ok,reason=reason)))
    assert ok==want
