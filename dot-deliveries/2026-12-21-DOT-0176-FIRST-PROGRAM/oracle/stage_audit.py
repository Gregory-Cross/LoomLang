"""Desk, independent arithmetic for the tagged-cons staged comparison.
Replays no authored meter or value-only predecessor, and has no native path.
"""
from collections import Counter
import json
from pathlib import Path
import sys
from check_matching import oracle

def width(x):
    return max(1,x.bit_length())

def add(x,w):
    a,b = width(x),width(w)
    return a+b+3*(max(a,b)+1)+4*width(2*(a+b+2)), width(x+w)

def cmp(x,y):
    a,b=width(x),width(y)
    return a+b+4+4*width(2*(a+b+2))+(2*a if a==b else 0),2

def base(c):
    return c["literal"]+c["local"]+c["call"]

def setup(t,m):
    c=Counter(literal=m*t,tuple=2*m+1,case=m+1)
    nats=sum(map(width,range(t)))
    return c,m*(2*t+nats+9)+4,m*(t+6)+3

def matrix(t,matchings,truth):
    m=len(matchings)
    N=m*m
    mates = []
    for edges in matchings:
        y = [None]*t
        for v,w in edges:
            y[v],y[w]=w,v
        assert None not in y
        mates.append(y)
    lengths=Counter()
    variable_W, variable_C = 0,0
    actual=[]
    for a in mates:
        row=[]
        for b in mates:
            x=n=0
            for _ in range(t//2):
                j=a[x]
                y=b[j]
                variable_W += 4+width(x)+width(j)    # two width-priced Gets
                w,c = add(n,2)
                variable_W += w
                variable_C += c
                w,c = cmp(y,0)
                variable_W += w
                variable_C += c
                n+=2
                if y == 0:
                    break
                x=y
            else:
                raise AssertionError("walk did not return in t/2 jumps")
            lengths[n//2] += 1
            w,c = cmp(n,t)
            variable_W += w
            variable_C += c
            row.append(int(n==t))
        actual.append(row)
    assert actual==truth
    J=sum(j*n for j,n in lengths.items())
    c=Counter(add=J,call=1+2*m+N+J,case=1+2*m+N,compare=N+J,
              get=2*m+2*N+2*J,literal=1+2*m+5*N+2*J,
              local=4+10*m+5*N+9*J,tuple=1+2*m+N)
    fixed_W = base(c)+3*(2*m+2*N)+8*(m+N)+4*(m+1)
    fixed_C = 5*(m+N)+3*(m+1)
    # The generator forms matchings in lex order. Each outer and inner
    # accumulator is prepended, then host normalization reverses both axes.
    raw = [r[::-1] for r in actual[::-1]]
    normalized=[r[::-1] for r in raw[::-1]]
    assert normalized==truth and raw[::-1]!=truth and [r[::-1] for r in raw]!=truth
    def distance(X,Y):
        return sum(x!=y for u,v in zip(X,Y,strict=True) for x,y in zip(u,v,strict=True))
    diff={"skipped_both":distance(raw,truth), "one_axis_only":distance(raw[::-1],truth)}
    return c,fixed_W+variable_W,fixed_C+variable_C,lengths,diff

def elimination(H):
    pending = [tuple(r) for r in H]
    rank=0
    tally = Counter()
    weighted_add=[0,0]
    column_log=[]
    while True:
        if not pending:
            tally["terminal_empty_list"]+=1
            break
        expected_length=len(pending[0])
        assert all(len(r)==expected_length for r in pending)
        if expected_length==0:
            tally["terminal_empty_row"]+=1
            break
        pivot=None
        pushed=[]
        this_col=Counter()
        for row in pending:
            x, *tail=row
            tail=tuple(tail)
            if x==0:
                pushed.append(tail)
                this_col["zero"]+=1
            elif pivot is None:
                pivot=tail
                a,c=add(rank,1)
                weighted_add[0]+=a
                weighted_add[1]+=c
                rank+=1
                this_col["pivot"]+=1
            else:
                pushed.append(tuple(a^b for a,b in zip(tail,pivot,strict=True)))
                this_col["xor"]+=1
                this_col["comb_pairs"]+=len(tail)
                this_col["max_comb_pairs"]=len(tail)
        for k,v in this_col.items():
            if k=="max_comb_pairs":
                tally[k]=max(tally[k],v)
            else:
                tally[k]+=v
        column_log.append({"in":len(pending),"out":len(pushed),"rank":rank, **this_col})
        if pushed:
            tally["restart"]+=1
            pending=pushed[::-1]
        else:
            tally["terminal_empty_list"]+=1
            break
    z,p,u,S,r,Q,T=(tally[k] for k in ("zero","pivot","xor","comb_pairs",
                                     "restart","terminal_empty_row","terminal_empty_list"))
    c=Counter(add=p,call=1+r+z+p+2*u+S,
              case=2+2*r+z+2*u+S,compare=z+2*p+2*u,get=4*(z+p+u)+2*Q+6*S,
              literal=2+r+5*z+8*p+6*u+2*Q+5*S,
              local=1+4*r+11*z+10*p+13*u+4*Q+3*T+6*S+u,
              tuple=2+2*r+z+2*u+S)
    cons=z+u+S
    nil=2+2*r+u
    assert c["case"]==c["tuple"]==cons+nil
    W=base(c)+3*c["get"]+24*c["compare"]+weighted_add[0]+8*cons+4*nil
    C=2*c["compare"]+weighted_add[1]+5*cons+3*nil
    depth=max(4,3+tally["max_comb_pairs"]) if u else 4
    return c,W,C,tally,column_log,depth,rank

def audit(rows):
    ref=oracle()
    answer=[]
    for row in rows:
        t=row["vertex_count"]
        rt=ref[t]
        H=rt["matrix"]
        assert H==row["host_normalized_matrix"]
        m=len(H)
        counts={}
        c,W,C=setup(t,m)
        counts["matching_setup"]={"paid_steps":c.total(),"W":W,"C":C,"paid_by_operation":dict(c)}
        c,W,C,jumps,normalization_controls=matrix(t,rt["matchings"],H)
        counts["matrix"]={"paid_steps":c.total(),"W":W,"C":C,"paid_by_operation":dict(c)}
        c,W,C,tally,columns,depth,rank=elimination(H)
        counts["elimination"]={"paid_steps":c.total(),"W":W,"C":C,"paid_by_operation":dict(c)}
        assert row["stages"]==counts
        event_sum=sum(x["paid_steps"] for x in counts.values())
        assert row["result"]==rank and row["depth_including_host"]==depth
        assert row["without_semantic_entry"]==event_sum and row["with_one_semantic_entry"]==1+event_sum
        assert row["own_event_count_includes_host_reassembly"] is False
        answer.append({"t":t,"ranks":rank,"matched_values_in_normalized_matrix":m*m,
                       "host_axis_normalization_controls":normalization_controls,"matrix_jump_histogram":jumps,
                       "columns":columns,"elimination_transition_counts":tally,
                       "stages":counts,"total_no_entry":event_sum,
                       "total_including_single_entry":1+event_sum,"max_frames":depth})
    return answer

if __name__=="__main__":
    input_path=Path(sys.argv[1])
    data=json.loads(input_path.read_text(encoding="utf-8"))
    print(json.dumps(audit(data), indent=2))
