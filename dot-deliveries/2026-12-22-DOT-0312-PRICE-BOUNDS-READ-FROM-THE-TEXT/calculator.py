"""Produce a finite rank-labelled proof table; checker replays the local inference independently."""
from bounds import Engine, Unknown, LIMIT_STATES, LIMIT_DEPTH, overall, start_args

def certify(doc,definition=None,args=None,policy=None,fault=None):
    # Domain: resolved/admitted E3 arithmetic subset; two simple preentry cases are classified first.
    is_start=definition is None
    if is_start and (doc['offered'][0] not in doc['admissions'] or not {'W','C'}<=doc['grant'].keys()):
        return {'definition':None,'args':None,'table':[],'bounds':overall(doc,None)}
    if is_start:definition=doc['program']['entry'];args=start_args(doc)
    engine=Engine(doc,policy,fault);table={};active=set();children=[]
    def rec(d,vals):
        key=(d,vals)
        if key in active:raise Unknown('no-decreasing-finite-rank-found')
        if key in table:return table[key]
        if len(active)>LIMIT_DEPTH or len(table)+len(active)>=LIMIT_STATES:raise Unknown('call-table-cap')
        active.add(key);ranks=[]
        def resolve(name,A):
            row=rec(name,A);ranks.append(row['rank']);return row['summary']
        summ=engine.definition(d,vals,resolve);rank=1+max(ranks,default=-1)
        row={'definition':d,'args':vals,'rank':rank,'summary':summ};table[key]=row;active.remove(key);return row
    root=rec(definition,args)['summary']
    return {'definition':definition,'args':args,'table':list(table.values()),'bounds':overall(doc,root,policy) if is_start else {'body':root}}
