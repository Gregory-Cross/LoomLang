"""Literal normalized source header guard, not a universal theorem equivalence checker."""
import re,json
from pathlib import Path
p=Path(__file__).resolve().parent
def header(file,name):
 x=(p/file).read_text();m=re.search(r'^theorem '+name+r'\b(.*?):=\s*(?:by\b|contextual_)',x,re.M|re.S);assert m
 return ' '.join(m.group(1).split())
pairs=[('eq','typed_eq'),('lt','equal_lt'),('min','fixed_min'),('mul','zero_mul'),('quotient','positive_quotient'),('bit','low_bit')]
for k,n in pairs:
 good=header('Meaning.lean','contextual_'+k);wrong=header('WeakStatements.lean',n)
 # Compare statement only; names not considered. Each weak statement compiles separately.
 assert good!=wrong
 print(k,'header DIFFERENT; weakened domain/slot/argument not full contract')
