"""depth.py TREE DOT0597 : does 0597's planner accept right texts as a build prints them, for another number of open calls than 64, and in the development mode?
And: seconds for the emitter, for plan+write+walk, over edition 3's and 4's sets, each text once."""
import sys,json,collections,time,pathlib
sys.dont_write_bytecode=True;T,D=sys.argv[1:3];sys.path[:0]=[D+'/independent',D,T+'/compiler/m2/machine']
import a1_emit
from source_plan import build,presentation_order
from canonical_writer import write
t=pathlib.Path(T)/'compiler/m2/editions'
S={3:[p.read_bytes() for p in sorted((t/'E3/tests/documents').glob('*.json'))],4:[x+b'\n' for x in (t/'E4/tests/starts.jsonl').read_bytes().split(b'\n')[:-1]]}
for ed,docs in S.items():
 for depth in (64,130):
  c=collections.Counter();te=tb=0
  for raw in docs:
   a=time.perf_counter()
   try:s=a1_emit.emit(raw,'production',depth=depth)[0]
   except Exception:c['no text']+=1;continue
   if b'root(run *r) { (void)r;' in s:c['only reports']+=1;continue
   b=time.perf_counter();te+=b-a;m=build(json.loads(raw),screened=True);w=write(m);tb+=time.perf_counter()-b
   c['yes' if s==w or s==write(presentation_order(s,m)) else 'NO']+=1
  print(f'E{ed}, {depth} open calls: {dict(c)}; emitter {te:.1f}s, plan+walk+writer {tb:.1f}s',flush=True)
