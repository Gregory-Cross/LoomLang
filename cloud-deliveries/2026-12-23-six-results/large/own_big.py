"""own_big.py DIR0423 STARTS: write the starts with own right objects that attack.py leaves to the streaming runner."""
import sys; sys.dont_write_bytecode = True; sys.path.append(sys.argv[1])
import checkers as ch, price
from objects import *
for n, k, v in (('sylvester', 'paley31', paley(31)), ('hoffman', 'triples-planes', hoffman())):
    d = ch.document(n, v, ch.duties(n), 'own-'+k); open(f'{sys.argv[2]}/own-{k}.json', 'wb').write(ch.enc(d)); print(k, price.run(d))
