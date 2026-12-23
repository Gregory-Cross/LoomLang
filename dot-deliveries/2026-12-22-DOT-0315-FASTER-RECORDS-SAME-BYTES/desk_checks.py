"""Independent mathematical sanity controls; not compiled-execution evidence."""
import itertools,json
def original_string(s):
    out=bytearray(b'"')
    escapes={34:b'\\"',92:b'\\\\',8:b'\\b',12:b'\\f',10:b'\\n',13:b'\\r',9:b'\\t'}
    for b in s:
        if b in escapes:out.extend(escapes[b])
        elif b<32:out.extend(('\\u00%02x'%b).encode())
        else:out.append(b)
    return bytes(out+b'"')
def patched_string(s):
    if all(b>=32 and b not in (34,92) for b in s):return b'"'+s+b'"'
    return original_string(s)
strings=['','A','a',' ','"','\\','\b','\t','\r','\n','\f','\x01','\x1f','é','⟨','😃']
ss=[(''.join(t)).encode() for k in range(4) for t in itertools.product(strings,repeat=k)]
assert all(original_string(s)==patched_string(s) for s in ss)
def remaining_model(s,spent):
    if not spent:return s
    t=list(s)
    for i in range(len(t)-1,-1,-1):
        if not spent:break
        n=int(t[i])-spent%10
        spent//=10
        if n<0:spent+=1;n+=10
        t[i]=str(n)
    if spent:raise ValueError('underflow')
    return ''.join(t).lstrip('0') or '0'
n=0
for length in (1,2,3,126,127,128,129,255):
    for value in (10**(length-1),10**length-1,10**(length-1)+1):
        for spent in (0,1,9,10,11,99,100,value//2,value):
            if spent<=value:
                assert remaining_model(str(value),spent)==str(value-spent);n+=1
print(json.dumps(dict(string_model_comparisons=len(ss),decimal_model_exact=n,scope='mathematical model, not C runtime test')))
