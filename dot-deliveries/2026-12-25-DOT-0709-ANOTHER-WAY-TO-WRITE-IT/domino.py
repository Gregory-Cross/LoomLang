"""Exact ordinary enumeration and two-state recurrence for 2-by-n domino tilings."""
import itertools
import json
import time

def enumerate_board(n):
    cells = {(i,j) for i in range(2) for j in range(n)}
    calls = 0
    def rec(rest):
        nonlocal calls
        calls += 1
        if not rest:
            return 1
        i,j = min(rest)
        out = 0
        for other in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if other in rest:
                out += rec(rest - {(i,j),other})
        return out
    t = time.perf_counter()
    count = rec(cells)
    return count,calls,time.perf_counter()-t

def recurrence(n,a,b):
    t = time.perf_counter()
    values = [1,1]
    for i in range(2,n+1):
        values.append(a*values[-1]+b*values[-2])
    return values[:n+1],max(0,n-1),time.perf_counter()-t

def main():
    rows = [enumerate_board(n) for n in range(11)]
    obs = [r[0] for r in rows]
    fits = [(a,b) for a,b in itertools.product(range(3),repeat=2)
            if all(obs[i]==a*obs[i-1]+b*obs[i-2] for i in range(2,6))]
    assert fits==[(1,1)]
    pred,steps,seconds=recurrence(10,*fits[0])
    assert obs==pred
    print(json.dumps({"training_n":[0,5],"heldout_n":[6,10],
        "fits":fits,"enumeration_count_calls_seconds":rows,
        "recurrence":pred,"recurrence_steps_to_10":steps,
        "recurrence_seconds":seconds,"all_equal":obs==pred},indent=2))
if __name__=="__main__":
    main()
