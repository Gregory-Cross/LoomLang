from codec import *
samples=[b'{"batch":"B","x":1}\n',b'{"x":1,"batch":"B"}\n',b'{ "batch":"B","x":1 }\n',b'{"a":1,"a":2}\n',b'{"a":1}\r\n',b'{"a":1}',b'{"a":1e99}\n',b'{"a":'+b'9'*5000+b'}\n',b'{"a":"\\ud800"}\n',b'\xff\n',b'\n',b'{"batch":"B","x":true}\n',b'{"batch":"B","x":1}\n']
for design in (1,2,3):
 e,d=Codec(design),Codec(design)
 for i,raw in enumerate(samples):assert d.decode(e.encode(raw))==raw,(design,i)
 print(design,len(samples),'exact')
bad=[b'[16,{}]\n',b'[true,{}]\n',b'[1,{}]\n',b'[1,{"batch":"B"}]\n',b'[0,{}]',b'[null,"%%%"]\n',b'[null,"YQpiCg=="]\n']
for x in bad:
 try:Codec(1).decode(x)
 except (ValueError,UnicodeError):continue
 raise AssertionError('bad accepted')
print('7 malformed envelopes refused')
