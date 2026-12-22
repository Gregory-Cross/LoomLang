"""Second value methods, not a Loom interpreter and no imports of its algorithms."""
from collections import deque
from itertools import permutations
from math import prod


def kirchhoff(n, edge_list):
    """Small graph Laplacian minor by signed permutation expansion."""
    d = [[0] * n for _ in range(n)]
    for a,b in edge_list:
        d[a][a] += 1
        d[b][b] += 1
        d[a][b] -= 1
        d[b][a] -= 1
    indices = range(1,n)
    def term(p):
        odd = sum(p[i] > p[j] for i in range(n-1) for j in range(i+1,n-1)) % 2
        return (-1 if odd else 1) * prod(d[i][p[i-1]] for i in indices)
    return sum(map(term,permutations(indices)))


def edge_slots(n):
    return [(u,v) for u in range(n) for v in range(u+1,n)]


def write_bits(n, edges):
    """Independent row order: left shift; encode graph dimension through marker."""
    h = set(tuple(sorted(e)) for e in edges)
    return 2**len(edge_slots(n)) + sum(
        (1 << k) * (uv in h) for k,uv in enumerate(reversed(edge_slots(n))))


def orbit_classes(n):
    """Breadth-first orbits under adjacent transpositions of vertex labels."""
    slots=edge_slots(n)
    verts=tuple(range(n))
    maps=[]
    for a in range(n-1):
        p=list(verts)
        p[a],p[a+1] = p[a+1],p[a]
        maps.append(tuple(slots.index(tuple(sorted((p[u],p[v])))) for u,v in slots))
    def step(mask, order):
        return sum(1 << j for i,j in enumerate(order) if mask & (1 << i))
    unseen=set(range(1<<len(slots)))
    result={}
    parts={}
    while unseen:
        start=min(unseen)
        found={start}
        work=deque([start])
        while work:
            h=work.popleft()
            for order in maps:
                nx=step(h,order)
                if nx not in found:
                    found.add(nx)
                    work.append(nx)
        codes={mask:write_bits(n, [uv for j,uv in enumerate(slots) if mask & (1 << j)])
               for mask in found}
        lo=min(codes.values())
        hi=max(codes.values())
        parts[lo]=tuple(sorted(found))
        assert found <= unseen
        unseen.difference_update(found)
        for h in found:
            result[h]=(lo,hi)
    return result,parts


def mask_for(n,edges):
    slots=edge_slots(n)
    return sum(1 << slots.index(tuple(sorted(e))) for e in edges)


if __name__ == "__main__":
    tree_cases = [(3,edge_slots(3)),(4,edge_slots(4)),(5,edge_slots(5)),
                  (4,[(0,1),(1,2),(2,3),(0,3)]),(4,[(0,1),(0,2),(1,2)])]
    assert [kirchhoff(n,e) for n,e in tree_cases]==[3,16,125,4,0]
    for n,c in [(3,4),(4,11)]:
        v,parts=orbit_classes(n)
        assert len(parts)==c and len(v)==2**len(edge_slots(n))
        print(n,"orbit codes and sizes:",[(k,len(h)) for k,h in sorted(parts.items())])
