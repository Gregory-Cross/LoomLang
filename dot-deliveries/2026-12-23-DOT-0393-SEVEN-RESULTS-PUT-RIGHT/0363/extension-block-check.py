"""Independent static expansion of all fixed blocks in mode4 variant."""
from model import LOOPS,encode
import extension
loops=LOOPS|{'extPrefix','extRows'};P=extension.PROGRAM
def block(name,chain=()):
 assert name not in chain,name
 sites=P['definitions'][name]['sites']
 return len(sites)+sum(block(s[1],chain+(name,)) for s in sites.values() if s[0]=='call' and s[1] not in loops)
K={k:block(k) for k in sorted(loops|{'check'})}
assert max(K.values())<=1000,K
print(encode(K).decode(),end='\n')
