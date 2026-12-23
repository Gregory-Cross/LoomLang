"""Tree-root tuple reduction; checker and predicate guarded, no runtime use."""
import argparse, copy, json, sys
from maker import wire
from model import run
from static_check import validate
def reduce_doc(doc,predicate):
    assert predicate(run(doc))
    old=doc
    while True:
        d=old['program']['definitions']['main'];root=d['root'];node=d['sites'][root]
        if node[0]!='tuple' or len(node[1])<=1:break
        # Obtain syntactic child closures without asking the paper evaluator.
        def subtree(s):
            n=d['sites'][s];k=n[0]
            if k in ('local','literal'):children=[]
            elif k in ('let','get'):children=n[1:]
            elif k=='tuple':children=n[1]
            elif k=='case':children=n[3:]
            elif k=='case_of':children=[n[1]]+[x[1] for x in n[3]]+([] if n[4] is None else [n[4]])
            elif k in ('prim','call'):children=n[2]
            else:children=n[1:]
            return {s}|set.union(set(),*(subtree(c) for c in children))
        for child in node[1]:
            z=copy.deepcopy(old); ddef=z['program']['definitions']['main']
            for s in subtree(child):del ddef['sites'][s]
            ddef['sites'][root][1].remove(child)
            try:validate(z,wire(z))
            except (AssertionError,KeyError):continue
            if predicate(run(z)):old=z;break
        else:break
    return old
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('document');p.add_argument('--reach');p.add_argument('--status');a=p.parse_args()
    if not (a.reach or a.status):p.error('state a reach or status property')
    with open(a.document) as f:d=json.load(f)
    z=reduce_doc(d,lambda x:(a.reach is None or a.reach in x['reach']) and (a.status is None or a.status==x['status']))
    sys.stdout.buffer.write(wire(z))
