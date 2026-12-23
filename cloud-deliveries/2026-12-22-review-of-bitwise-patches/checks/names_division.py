"""names_division.py PROGRAM.ML: the place that the names change (always_miss.py) doesn't reach by itself after patch 2: the children of a division."""
import sys
p=sys.argv[1]; t=open(p,encoding='utf-8').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
r('            let found = identify numbers key in\n            let reference = match found with','            let found = None in\n            let reference = match found with')
r('"binary_digits",str (binary_digits bits);"interned",Json.Bool (Option.is_some found)]','"binary_digits",str (binary_digits bits)]')
open(p,'w',encoding='utf-8').write(t)
