"""Blind structural scan of pinned start inputs, not expected answers."""
from collections import defaultdict
from pathlib import Path
import json
import sys

D = Path(sys.argv[1])

def scan(doc):
    """Syntax, not a claim that admission or the grant reaches a site."""
    result=defaultdict(list)
    for n, definition in doc["program"]["definitions"].items():
        sites=definition["sites"]
        root=definition["root"]

        def below(k):
            tag,*r=sites[k]
            if tag in ('local','literal'): return []
            if tag=='call': return r[1]
            if tag=='tuple': return r[0]
            if tag=='case': return [r[2]]
            if tag=='let': return r
            if tag=='prim': return r[1]
            if tag=='case_of':
                return [r[0],*[a[1] for a in r[2]], *([r[3]] if r[3] is not None else [])]
            raise ValueError((k,tag))

        def descendants(k):
            seen=set()
            todo=[k]
            while todo:
                s=todo.pop()
                if s in seen: continue
                seen.add(s)
                todo.extend(below(s))
            return seen

        def used(k,binder):
            return any(sites[s]==["local",binder] for s in descendants(k))

        def tail_self(k):
            tag,*r=sites[k]
            if tag=='call': return r[0]==n
            if tag=='let': return tail_self(r[1])
            if tag=='case_of':
                return any(tail_self(x) for x in below(k)[1:])
            return False

        def kind_sets(k):
            """Leaves on tail-decomposed arm paths (not dynamic reach)."""
            tag,*r=sites[k]
            if tag=='let': return kind_sets(r[1])
            if tag=='case_of':
                return set().union(*(kind_sets(x) for x in below(k)[1:]))
            return {"self" if tag=='call' and r[0]==n else "nonself"}
        
        for k in sorted(descendants(root)):
            node=sites[k]
            tag,*r=node
            if tag=='case_of':
                result['analysis'].append([n,k])
                arms=[a[1] for a in r[2]]
                all_bodies=below(k)[1:]
                if any(any(sites[s][0]=="case_of" for s in descendants(a)) for a in all_bodies):
                    result["nested_in_branch"].append([n,k])
                options=[kind_sets(x) for x in all_bodies]
                if any("self" in x for x in options) and any("nonself" in y for y in options):
                    result['selftail_vs_return_written'].append([n,k])
                for i,a in enumerate(arms):
                    bn=n+"."+k+".b"+str(i)
                    if not used(a,bn):
                        result["unused_binder_written"].append([n,k,i,r[2][i][0]])
            if tag=='let':
                init,body=r
                bn=n+"."+k
                if sites[init][0]=="case_of" and used(body,bn):
                    result["postjoin_binder_read_written"].append([n,k,init,body])
                    if any(sites[s][0] in ("call","prim","tuple","case")
                           and used(s,bn) for s in descendants(body)):
                        result["postjoin_call_prim_or_formation_written"].append([n,k])
            if tag in ("call","prim","tuple","case"):
                for j,child in enumerate(below(k)):
                    if any(sites[s][0]=="case_of" for s in descendants(child)):
                        result["analysis_in_priced_operand_any_depth"].append([n,k,j])
                    if tag=="call" and any(sites[s][0]=="case" for s in descendants(child)):
                        result["constructor_in_call_operand"].append([n,k,j])
            if tag=='call':
                result['any_call'].append([n,k])
        if tail_self(root):
            result['tail_self_in_definition'].append([n,root])
    return dict(result)
    
def inventory(file):
    docs=json.loads((D/file).read_text())
    assert len(docs)==len({d['start'] for d in docs})
    by={d['start']:scan(d) for d in docs}
    shape_names=['analysis','nested_in_branch','selftail_vs_return_written',
                 'tail_self_in_definition','any_call','unused_binder_written',
                 'analysis_in_priced_operand_any_depth','constructor_in_call_operand',
                 'postjoin_binder_read_written','postjoin_call_prim_or_formation_written']
    return {
        'starts':len(by),
        'programs':len({x['context']['program'] for x in docs}),
        'syntax_by_shape':{name:[site for site,s in by.items() if s.get(name)] for name in shape_names},
        'details':by,
    }

print(json.dumps({'B6':inventory('b6-program-starts.json'),'B8':inventory('b8-program-starts.json')},indent=2))
