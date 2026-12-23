import json
from programs import D,emit,standalone_power
m=json.loads((D/'GENERATED-BINDINGS.json').read_text())
for e in (2**62-1,2**62):
 for s in ('old','tail'):
  emit(f'power-depth-{e}-{s}',standalone_power(s),[2,e,3],pow(2,e,3),m)
(D/'GENERATED-BINDINGS.json').write_text(json.dumps(m,indent=2)+'\n')
