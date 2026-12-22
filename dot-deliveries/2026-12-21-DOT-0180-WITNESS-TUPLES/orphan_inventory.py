"""Static applicability cross-check for the one non-equivalent survivor."""
from pathlib import Path
from collections import Counter
import json,sys
from blind_panel import files,duplicate_pairs,not_natural

def shadow_children(node):
    if not isinstance(node,list) or not node:
        raise ValueError
    k=node[0]
    if k in ('literal','local') and len(node)==2:
        return ()
    if k=='call' and len(node)==3 and isinstance(node[2],list):
        return node[2]
    if k=='tuple' and len(node)==2 and isinstance(node[1],list):
        return node[1]
    if k in ('add','sub','get','let') and len(node)==3:
        return node[1:]
    if k=='length' and len(node)==2:
        return node[1:]
    if k=='case' and len(node)==4:
        return node[3:]
    raise ValueError

counts=Counter();where=[];unclear=[]
for suite,p in files(Path(sys.argv[1])):
    try:
        d=json.loads(p.read_bytes(),object_pairs_hook=duplicate_pairs,
                     parse_float=not_natural,parse_constant=not_natural)
    except (ValueError,UnicodeError,RecursionError):
        counts['document-byte-grammar-earlier']+=1;continue
    try:
        bad=[]
        for x,f in d['program']['definitions'].items():
            seen=set(); stack=[f['root']]; sites=f['sites']
            while stack:
                s=stack.pop()
                if s in seen: continue
                seen.add(s)
                stack.extend(shadow_children(sites[s]))
            bad.extend((x,s) for s in sorted(set(sites)-seen))
        if bad:
            counts['known-syntactic-orphans']+=1
            where.append({'suite':suite,'file':p.name,'orphans':bad})
        else:
            counts['each-known-site-has-path']+=1
    except (AttributeError,KeyError,IndexError,ValueError,TypeError):
        counts['independent-syntax-or-resolution-fault']+=1
        unclear.append([suite,p.name])
print(json.dumps({'counts':dict(sorted(counts.items())),'orphans':where,
                  'earlier_syntax_or_resolution':unclear},sort_keys=True,indent=2))
