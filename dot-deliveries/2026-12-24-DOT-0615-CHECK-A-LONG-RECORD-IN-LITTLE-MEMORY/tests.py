"""Synthetic ordinary arithmetic accounting exercises, not actual records."""
import io,json,copy
from check_accounting import check,Incomplete

def encode(xs):
    return io.BytesIO(b''.join(json.dumps(x).encode()+b'\n' for x in xs))

def healthy():
    left=[40,5]; acc=[0,0]; rows=[]
    for i,(w,c) in enumerate([(1,0),(1,0),(1,0),(33,3)]):
        after=[left[0]-w,left[1]-c]; acc=[acc[0]+w,acc[1]+c]
        rows.append(dict(kind='private-event',observer='ordinary',phase='Commit',terminal={'commit':{}},initial=[40,5],balances_before=left,requested=[w,c],event_debit=[w,c],settled=after,committed_pair=acc,committed_prefix_before=i,committed_prefix_after=i+1))
        left=after
    rows.append(dict(kind='public-projection',observer='ordinary',projection={'result':7}))
    return rows

def run():
    good=healthy(); out=check(encode(good),[40,5],7)
    assert out['paid']==(36,3)
    print('healthy arithmetic exercise: consistent')
    # Each omission/type/value error models ordinary accidental damage to a data field.
    cases=[]
    for name in ['requested','event_debit','settled','balances_before','initial','committed_pair','committed_prefix_before','committed_prefix_after']:
        x=copy.deepcopy(good);del x[0][name];cases.append(('missing '+name,encode(x)))
    for name,val in [('requested',None),('event_debit',[1]),('settled',[40,5]),('balances_before',[39,5]),('initial',[-1,5]),('committed_pair',[0,0]),('committed_prefix_before',-1),('committed_prefix_after','1')]:
        x=copy.deepcopy(good);x[0][name]=val;cases.append(('bad data '+name,encode(x)))
    cases.extend([('duplicate event',encode(good[:1]+good)),('missing ending',encode(good[:-1])),('short last line',io.BytesIO(encode(good).getvalue()[:-1])),('unexpected trailing line',encode(good+[good[-1]]))])
    assert len(cases)==20
    for name,stream in cases:
        try: check(stream,[40,5],7)
        except Incomplete: print(name+': incomplete')
        else: raise AssertionError(name)
if __name__=='__main__':run()
