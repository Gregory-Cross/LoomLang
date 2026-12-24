"""Does this C text do what this start asks? A second checker of compiled programs, for edition 4. It shares nothing with the compiler's printer.

    python3 -B checker.py TEXT.c START.json [ordinary|linked-exact [DEPTH]]     exit 0 and the record after a yes, exit 1 and a reason after a no

DEPTH is how many calls the build lets be open at once: `D` under `stack` in its manifest. Without it: the text's own A1_DEPTH, or else 64.
With a wrong one a right text gets "canonical capacities", as its tables have other sizes.

A yes means: every word of the text was read, it is the program of this start and no other C, and run by the rules of edition 4 with the start's
input, grant and schedule it gives exactly the record that follows. It holds for this one start and observer. It does not mean that the start is
admitted (ask the evaluator: the program refuses or only reports on one that isn't), that the runtime (a1_runtime.c and its neighbours), the C
compiler and the machine do their part, or that stack, memory and time suffice. A no means only that the checker did not get through; the
reason names the part. Always no, although the text may be right: programs with a ground of their own, with a screened analysis or
with a call that no rule fits; a case number of 2^64 or more in the pool; a line of more than 4,000,000 bytes;
more than 400,000 steps; a shift that makes more than 100,000 digits."""
import sys,json
from rule_reader import parse,bind_source,body_check,check
from invariants import local_shape,plans,diagnostics,unscreened
from rule_machine import Machine
MAX_TEXT=4_000_000
def relation(raw,doc,depth=None):
 phase='text'
 try:
  m=parse(raw)
  check(m['profile']=='a4-pair','E4 profile required');check(depth is None or depth>0 and m['depth'] in (None,depth),'another depth in the text');m['depth']=m['depth'] or depth or 64
  phase='source';bind_source(doc,m);m['source_parameters']={n:d['parameters'] for n,d in doc['program']['definitions'].items()}
  phase='eligibility';unscreened(m)
  phase='storage';local_shape(m,doc);plans(m)
  phase='body';body_check(m);phase='diagnostics';diagnostics(m)
  return m,None
 except Exception as e:return None, f'{phase}: {type(e).__name__}: {str(e).replace(chr(10)," ")[:170]}'
def examine(text,start,observer='ordinary',steps=400_000,depth=None):
 m,why=relation(text,start,depth)
 if m is None:return False,('no at '+why).encode()
 try:
  check(observer in ('ordinary','linked-exact'),'observer')
  run=Machine(m,start,limit=steps)
  _,end,sample,_=run.run()
  return True,run.printer.render(observer,end,sample)
 except (KeyError,TypeError) as e:return False,('no at abstract execution: the start lacks a member or has one of another kind, so it is not admitted: '+repr(e)[:100]).encode()
 except Exception as e:return False,('no at abstract execution: '+type(e).__name__+': '+str(e)[:150]).encode()
if __name__=='__main__':
 from pathlib import Path
 sys.set_int_max_str_digits(0)
 try:
  assert len(sys.argv) in (3,4,5)
  t=Path(sys.argv[1]).read_bytes();d=Path(sys.argv[2]).read_bytes()
  assert len(d)<=MAX_TEXT
  ok,r=examine(t,json.loads(d),sys.argv[3] if len(sys.argv)>3 else 'ordinary',depth=int(sys.argv[4]) if len(sys.argv)>4 else None)
  sys.stdout.buffer.write((b'yes (assuming admitted start)\n' if ok else b'')+r+(b'' if ok else b'\n'));raise SystemExit(not ok)
 except (OSError,ValueError,AssertionError,MemoryError,RecursionError) as e:
  print('no: '+str(e)[:160]);raise SystemExit(1)
