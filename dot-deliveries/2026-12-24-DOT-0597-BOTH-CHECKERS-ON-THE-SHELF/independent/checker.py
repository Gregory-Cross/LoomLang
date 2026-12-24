"""E4 independent text/abstract-record checker. No emitter imports or C runs."""
import sys,json
from rule_reader import parse,bind_source,body_check,check
from invariants import local_shape,plans,diagnostics,unscreened
from rule_machine import Machine
MAX_TEXT=4_000_000
def relation(raw,doc):
 phase='text'
 try:
  m=parse(raw)
  check(m['profile']=='a4-pair','E4 profile required')
  phase='source';bind_source(doc,m);m['source_parameters']={n:d['parameters'] for n,d in doc['program']['definitions'].items()}
  phase='eligibility';unscreened(m)
  phase='storage';local_shape(m,doc);plans(m)
  phase='body';body_check(m);phase='diagnostics';diagnostics(m)
  return m,None
 except Exception as e:return None, f'{phase}: {type(e).__name__}: {str(e).replace(chr(10)," ")[:170]}'
def examine(text,start,observer='ordinary',steps=400_000):
 m,why=relation(text,start)
 if m is None:return False,('no at '+why).encode()
 try:
  check(observer in ('ordinary','linked-exact'),'observer')
  run=Machine(m,start,limit=steps)
  _,end,sample,_=run.run()
  return True,run.printer.render(observer,end,sample)
 except Exception as e:return False,('no at abstract execution: '+type(e).__name__+': '+str(e)[:150]).encode()
if __name__=='__main__':
 from pathlib import Path
 try:
  assert len(sys.argv) in (3,4)
  t=Path(sys.argv[1]).read_bytes();d=Path(sys.argv[2]).read_bytes()
  assert len(d)<=MAX_TEXT
  ok,r=examine(t,json.loads(d),sys.argv[3] if len(sys.argv)>3 else 'ordinary')
  sys.stdout.buffer.write((b'yes (assuming admitted start)\n' if ok else b'')+r+(b'' if ok else b'\n'));raise SystemExit(not ok)
 except (OSError,ValueError,AssertionError,MemoryError,RecursionError) as e:
  print('no: '+str(e)[:160]);raise SystemExit(1)
