"""cover(rows: {id:set}, cost, must) -> (chosen ids, lower bound): exact by HiGHS"""
import numpy as np, scipy.sparse as sp
from scipy.optimize import milp, LinearConstraint, Bounds
def cover(rows, cost=None, limit=50):
    ids=list(rows); keys=sorted({k for r in rows.values() for k in r}); ki={k:i for i,k in enumerate(keys)}
    r=[];c=[]
    for j,i in enumerate(ids):
        for k in rows[i]: r.append(ki[k]); c.append(j)
    A=sp.csr_matrix((np.ones(len(r)),(r,c)),shape=(len(keys),len(ids)))
    cst=np.array([1+(cost[i] if cost else 0) for i in ids],float)
    s=milp(cst,constraints=LinearConstraint(A,1,np.inf),integrality=np.ones(len(ids)),bounds=Bounds(0,1),options=dict(time_limit=limit,mip_rel_gap=0))
    got=[i for i,x in zip(ids,s.x) if x>.5]; assert set().union(*(rows[i] for i in got))==set(keys)
    return got,s.mip_dual_bound,s.status
