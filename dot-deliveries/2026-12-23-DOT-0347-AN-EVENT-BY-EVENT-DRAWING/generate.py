# Synthetic renderer fixtures. Not a Loom semantic run.
import json,sys
from pathlib import Path
def make(n,observer):
    ctx={'selection':['d','s1',1]}; base={'batch':'synthetic','start':f'layout-{n}','observer':observer,'edition':'E3'}
    bal=[n+3,2]; initial=bal[:]; prefix=0; out=[]
    for i in range(n):
        event='entry' if i==0 else 'call' if i==1 else 'tuple' if i==2 else 'local'
        debit=[4,2] if i==2 else [1,0]; after=[bal[j]-debit[j] for j in range(2)]
        site=f's{i}'; act=None if i==0 else 1 if i==1 else 2
        publication={'activation':1} if i==0 else {'activation':2} if i==1 else {'reference':['formed',1],'header':{'kind':'tuple','arity':1},'slots':['two']} if i==2 else {'reference':'two'}
        commit={'activation':1 if i==0 else 2 if i==1 else act,'commit_ordinal':i+1,'definition':'d','occurrence':site,'site':'d.'+site,'visit':1}
        out.append(dict(base,kind='private-event',event=event,definition='d',occurrence=site,site='d.'+site,visit=1,activation=act,initial=initial,balances_before=bal,settled=after,event_debit=debit,committed_prefix_before=prefix,committed_prefix_after=prefix+1,start_context=ctx,terminal={'commit':commit},fragments=[{'phase':'Commit','debit':debit,'paid_event':commit,'publication':publication}]))
        bal=after;prefix+=1
        if i==1:
            sample=bal[:]
            out.append(dict(base,kind='private-structure',start_context=ctx,available=bal,committed_prefix=prefix,transition='rule-selection',activation=1,site='d.s1',callee_activation=2,selection='matched',rejected=[{'rule':0}],selected={'rule':1}))
    projection={'result':'synthetic result'}
    if observer=='linked-exact':projection.update(selected_debit=[1,0],available=sample)
    out.append(dict(base,kind='public-projection',projection=projection))
    return ''.join(json.dumps(x,separators=(',',':'))+'\n' for x in out)
if __name__=='__main__':
    Path(sys.argv[2]).write_text(make(int(sys.argv[1]),'linked-exact'))
