from pathlib import Path
from subprocess import run, PIPE
from tempfile import TemporaryDirectory
import json, resource, sys, time
tool=Path(__file__).resolve().parents[1]/'delivery'/'record-diff.py'
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
def enc(x): return json.dumps(x,separators=(',',':')).encode()+b'\n'
def test(name,a,b,start=b'{}\n'):
 with TemporaryDirectory() as t:
  p=Path(t)
  for fn,v in (('s',start),('l',a),('r',b)): (p/fn).write_bytes(v)
  result=run([sys.executable,'-B',str(tool),str(p/'s'),str(p/'l'),str(p/'r')],stdout=PIPE,stderr=PIPE,timeout=10)
  print('==',name,'exit',result.returncode)
  print(result.stdout.decode('utf-8','replace'),end='')
  print(result.stderr.decode('utf-8','replace'),end='')
# Numeric structures displayed with JSON string quotations that suggest a different JSON kind.
test('nested number vs absent',b'{"a":[1,2.0]}\n',b'{}\n')
test('nested number vs text same spelling',b'{"a":[1,2.0]}\n',b'{"a":["1","2.0"]}\n')
# Malformed start is accepted when it parses; even duplicate names, lists, nonfinite.
for name,start in [('start list',b'[]'),('start duplicate',b'{"d":2,"d":3}'),('start nonfinite',b'{"d":NaN}')]:
 test(name,b'{"d":2}\n',b'{"d":3}\n',start)
# Same raw bytes but both malformed: caveat covers correctness but no validation.
test('same malformed',b'not json\n',b'not json\n')
test('duplicate row',b'{"a":1,"a":1}\n',b'{"a":2}\n')
test('cut',b'{"a":1}',b'{"a":2}\n')
test('EOF cut extra',b'',b'{"a":2}')
# Text path escaping and length
test('control text',enc({'a\n\t\x1b':'one'}),enc({'a\n\t\x1b':'two'}))
test('huge path key',enc({'z'*1000:1}),enc({'z'*1000:2}))
test('huge numeric',b'{"a":'+b'9'*1001+b'}\n',b'{"a":'+b'8'*1001+b'}\n')
test('number spelling',b'{"a":0}\n',b'{"a":-0}\n')
test('possible alignment repeated',b'{"a":1}\n{"a":2}\n',b'{"a":2}\n{"a":1}\n')
# Quoted pricing despite lack of reached facts; contradictory chronology and invalid metadata.
test('fake call quote after commit',enc({'event':'call','event_debit':999,'fragments':[{'phase':'Commit'},{'phase':'Quote'}],'requested':0}),enc({'event':'call','event_debit':888,'fragments':[{'phase':'Quote'}],'requested':0}))
test('fake size pass',enc({'event':'add','fragments':[{'phase':'SizePass','construction':999},{'phase':'Quote','operand_headers':[{'kind':'natural','width':2},{'kind':'natural','width':2}]}],'requested':0}),enc({'event':'add','fragments':[{'phase':'Quote','operand_headers':[{'kind':'natural','width':2},{'kind':'natural','width':2}]}],'requested':0}))
test('invalid zero tuple arity',enc({'event':'tuple','fragments':[{'phase':'Quote','arity':0,'contribution_reads':[]}],'requested':0}),enc({'event':'tuple','fragments':[{'phase':'Quote','arity':0,'contribution_reads':[]}],'requested':1}))
test('string width unknown',enc({'event':'add','fragments':[{'phase':'Quote','operand_headers':[{'kind':'natural','width':'2'},{'kind':'natural','width':'2'}]}],'requested':0}),enc({'event':'add','fragments':[{'phase':'Quote','operand_headers':[{'kind':'natural','width':2},{'kind':'natural','width':2}]}],'requested':0}))
# Valid JSON encoding variants; UTF-16 as raw JSONL can split line at byte LF, while BOM is accepted in UTF8.
test('BOM',b'\xef\xbb\xbf{"a":1}\n',b'{"a":1}\n')
test('surrogate key',b'{"\\ud800":1}\n',b'{"\\ud800":2}\n')
