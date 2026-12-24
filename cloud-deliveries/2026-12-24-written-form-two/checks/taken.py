"""taken.py FROM TO: do the reference evaluator and the page's engine take what the tool makes of drawn texts?"""
from h import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import draw_text, collections
c = collections.Counter()
for i in range(int(sys.argv[1]), int(sys.argv[2])):
    try: P = L.Program(draw_text.draw(i))
    except L.Refused: continue
    x = run(P.doc); c['evaluator refuses' if isinstance(x, str) else 'runs'] += 1
    if isinstance(x, str): print(i, x)
print(dict(c))
