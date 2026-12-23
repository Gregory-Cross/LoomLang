"""Small replay checker. Trusts the local rules in bounds, not rank search or proposed summaries."""
from bounds import Engine, Unknown, LIMIT_STATES, LIMIT_DEPTH, overall, start_args

def tuples(x):
    if isinstance(x,list):return tuple(tuples(v) for v in x)
    if isinstance(x,dict):return {k:tuples(v) for k,v in x.items()}
    return x

def _check(doc,certificate,definition=None,args=None):
    cert=tuples(certificate);is_start=definition is None
    if is_start and (doc['offered'][0] not in doc['admissions'] or not {'W','C'}<=doc['grant'].keys()):
        return cert=={'definition':None,'args':None,'table':(),'bounds':overall(doc,None)}
    if is_start:definition=doc['program']['entry'];args=start_args(doc)
    if cert['definition']!=definition or cert['args']!=args or len(cert['table'])>LIMIT_STATES:return False
    engine=Engine(doc);checked={};ranks={};used={}
    for row in sorted(cert['table'],key=lambda r:r['rank']):
        if set(row)!= {'definition','args','rank','summary'}:return False
        rank=row['rank'];key=(row['definition'],row['args']);deps=set()
        if type(rank) is not int or not 0<=rank<=LIMIT_STATES or key in checked:return False
        def resolve(d,A):
            selected=(d,A)
            if selected not in checked or ranks[selected]>=rank:raise Unknown('unproved-child-or-nondecreasing-rank')
            deps.add(selected);return checked[selected]
        try:actual=engine.definition(*key,resolve)
        except (Unknown,KeyError,TypeError,ValueError,RecursionError):return False
        if actual!=row['summary']:return False
        checked[key]=actual;ranks[key]=rank;used[key]=deps
    start=(definition,args)
    if start not in checked:return False
    seen=set();todo=[start]
    while todo:
        key=todo.pop()
        if key in seen:continue
        seen.add(key);todo.extend(used[key])
    if seen!=set(checked):return False
    return cert['bounds']==(overall(doc,checked[start]) if is_start else {'body':checked[start]})


def check(doc,certificate,definition=None,args=None):
    try:return _check(doc,certificate,definition,tuples(args))
    except (Unknown,KeyError,TypeError,ValueError,IndexError,AttributeError,RecursionError):return False
