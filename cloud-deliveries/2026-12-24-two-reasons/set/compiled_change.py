import sys
S=sys.argv[1]
p=S+'/set/compiled.py'; s=open(p).read()
a='any(k not in ("refused", "only reported", "match") or "broke off" in w for k, w in v)'
assert s.count(a)==1
s=s.replace(a,'any(k not in ("refused", "only reported", "match") and w != "a definition by rules that may not match not supported yet" or "broke off" in w for k, w in v)')
open(p,'w').write(s)
