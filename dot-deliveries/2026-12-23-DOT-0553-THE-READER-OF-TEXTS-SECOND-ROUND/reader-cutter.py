import hashlib, sys
from pathlib import Path
CASES=[
 (b'goto stop;', 'goto stop ;'),
 (b'gotostop;', 'gotostop ;'),
 (b'return false;', 'return false ;'),
 (b'returnfalse;', 'returnfalse ;'),
 (b'return false0;', 'return false0 ;'),
 (b'goto\tstop;\n', 'goto stop ;'),
 (b'goto\nstop;', 'goto stop ;'),
 (b'r->activation', 'r -> activation'),
 (b'r- >activation', 'r - > activation'),
 (b'if(b==0)', 'if ( b == 0 )'),
 (b'if(b= =0)', 'if ( b = = 0 )'),
 (b'b?0:1', 'b ? 0 : 1'),
 (b'a1_step(r,&f,12)', 'a1_step ( r , & f , 12 )'),
 (b'a1_step(r,&f,12u)', 'a1_step ( r , & f , 12u )'),
 (b'a1_step(r,&f,12abc)', 'a1_step ( r , & f , 12abc )'),
 (b'9223372036854775808u', '9223372036854775808u'),
 (b'9223372036854775808 u', '9223372036854775808 u'),
 (b'012', '012'),
 (b'1.0', '1.0'),
 (b'goto/**/stop;', 'goto stop ;'),
 (b'got/**/ostop;', 'got ostop ;'),
 (b'goto// comment\nstop;', 'goto stop ;'),
 (b'"x'+bytes([92])+b'303'+bytes([92])+b'251"', ('"x'+chr(92)+'303'+chr(92)+'251"',)),
 (b'"x'+bytes([92])+b'303"', ('"x'+chr(92)+'303"',)),
 (b'"'+bytes([92])+b'000"', ('"'+chr(92)+'000"',)),
 (b'"'+bytes([92])+b'0"', ('"'+chr(92)+'0"',)),
 (b'"alpha"', '"alpha"'),
 (b'"al""pha"', '"al" "pha"'),
 (b'go'+bytes([92,10])+b'to stop;', None),
 (b'go'+bytes([92,13,10])+b'to stop;', None),
 (b'1e+2', '1e+2'),
 (b'1e +2', '1e + 2'),
 (b'.5e-2', '.5e-2'),
 (b'x>>=2', 'x >>= 2'),
 (b'x> >=2', 'x > >= 2'),
 (b'/* unterminated', None),
 (b'"unclosed', None),
 (b'goto\x00stop;', None),
 (b'goto\xc3\xa9;', None),
 (b'??=define', None),
]
target=Path(__file__).resolve().parent/'delivery'/'cutter.py'
assert hashlib.sha256(target.read_bytes()).hexdigest()=='4edb5d56ec118dec5b7e65addacdf7a6d42c482a2b014366ca3b6b26cdde5be2'
sys.path.insert(0,str(target.parent))
from cutter import cut,join,Outside
ok=0
for i,(raw,exp) in enumerate(CASES,1):
    exp=tuple(exp.split()) if isinstance(exp,str) else exp
    try:
        words,end=cut(raw)
        actual=tuple(w.value.decode('ascii') for w in words)
        rebuilt=join(words,end)==raw
        pos=0
        spans=True
        for w in words:
            pos+=len(w.before)
            spans &= (pos==w.at and raw[pos:pos+len(w.value)]==w.value and w.line==raw[:pos].count(b'\n')+1)
            pos+=len(w.value)
        spans &= pos+len(end)==len(raw)
        passed=(actual==exp and rebuilt and spans)
        note=f'tokens={len(actual)} rebuild={rebuilt} spans={spans} actual={actual!r}'
    except Outside as e:
        passed=exp is None
        note=f'OUTSIDE {e}'
    ok+=passed
    print(f'{i:02d} {passed} expected={exp!r} {note}')
print(f'TOTAL {ok}/{len(CASES)}')
assert ok==len(CASES)
