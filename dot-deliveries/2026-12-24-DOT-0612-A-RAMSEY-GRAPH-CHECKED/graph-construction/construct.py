import json
from pathlib import Path
from itertools import combinations

OUT=Path(__file__).parent
def paley(p):
    residues={x*x % p for x in range(1,p)}
    return [sum(1<<j for j in range(p) if (j-i)%p in residues) for i in range(p)]

def exoo():
    red={1,2,7,10,12,13,14,16,18,20,21}
    repaired={(4,5),(5,6),(6,7),(7,8),(13,14),(14,15),(15,16),(16,17),
              (23,24),(24,25),(30,31),(33,34),(39,40),(40,41),(41,42),(11,32)}
    rows=[0]*42
    for a,b in combinations(range(1,43),2):
        d=b-a
        if min(d,43-d) in red and (a,b) not in repaired:
            rows[a-1] |= 1<<(b-1)
            rows[b-1] |= 1<<(a-1)
    assert len(repaired)==16
    assert all(min(b-a,43-(b-a)) in red for a,b in repaired)
    return rows

def main():
    data=[]
    for n,k,rows,flip in [(5,3,paley(5),(0,2)),(17,4,paley(17),(0,3)),(42,5,exoo(),(10,31))]:
        data.append({"name":f"n{n}-healthy","input":[n,k,k,rows]})
        a,b=flip
        wrong=rows.copy()
        wrong[a]^=1<<b;wrong[b]^=1<<a
        data.append({"name":f"n{n}-flip","input":[n,k,k,wrong],"flip":[a,b]})
    (OUT/"GRAPHS.json").write_text(json.dumps(data,indent=2)+"\n")
if __name__=="__main__":main()
