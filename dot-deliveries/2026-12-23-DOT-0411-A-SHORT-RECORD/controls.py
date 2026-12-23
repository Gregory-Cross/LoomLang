from encode import *
from decode import *
import random
h=head(b'{"x":"long-long-name"}')
assert readhead(wire(h))==h
r=random.Random(411)
data=[b'{}\n',b'{"x":"long-long-name","y":"long-long-name"}\n',b'["abcabcabcabcabcabc"]\n',b'"'+b'a'*200000+b'"\n']
for n in (32,512,8192):
 data.append(base64.b64encode(r.randbytes(n))+b'\n')
for b in data:
 c=line(b,h);assert decode(c,h)==b
 assert len(c)<=len(wire(['r',b64(b)]))
 print('model',len(b),len(c))
# Every prefix of a short line with no final LF is not a completed line.
c=line(data[1],h)
for j in range(len(c)):
 try:decode(c[:j],h)
 except (ValueError,TypeError,json.JSONDecodeError):pass
 else:raise AssertionError(j)
for v in [['c',[['b',1,10]]],['c',[['h',100]]],['r','AA=='],['c',['YQ==']],['r','e30K'],['c',[['b',True,10]]]]:
 b=wire(v)
 try:q=decode(b,h)
 except (ValueError,TypeError):continue
 assert line(q,h)==b
print('seven model raw controls, all proper short-line cuts rejected, six malformed/alternate form controls')
