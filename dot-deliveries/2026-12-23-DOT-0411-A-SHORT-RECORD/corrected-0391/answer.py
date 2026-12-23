"""Proposed A1 answer table, no E3 runtime dependency. Exact keys, no digest equality."""
import json
def natural(s):
    return type(s)is str and bool(s) and s.isascii() and s.isdigit() and (s=='0' or s[0]!='0')
def name(s):
    return type(s)is str and all(ord(c)>=32 and not 0xd800<=ord(c)<=0xdfff and c not in ".(),⟨⟩" for c in s)
def index(i,n):
    return type(i)is int and 0<=i<n
def wire(x):
    return (json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
def child(row,n):
    if type(row)is not list or not row:raise ValueError('row form')
    k=row[0]
    if k=='n' and len(row)==2 and natural(row[1]):return []
    if k=='t' and len(row)==2 and type(row[1])is list and all(index(j,n) for j in row[1]):return row[1]
    if k=='c' and len(row)==4 and name(row[1]) and natural(row[2]) and index(row[3],n):return [row[3]]
    raise ValueError('node form/reference')
def canonical(nodes,roots):
    """Arbitrary memory IDs (list indices); only reachable nodes examined."""
    n=len(nodes)
    if type(roots)is not list or not roots or not all(index(r,n) for r in roots):raise ValueError('root')
    rows=[];tags=[];tagmap={};ids={};memo={};active=set()
    for r in roots:
        if r in memo:continue
        # A frame stores an iterator instead of duplicating an entire child list.
        active.add(r);stack=[(r,iter(child(nodes[r],n)))]
        while stack:
            j,it=stack[-1]
            q=next(it,None)
            if q is not None:
                if q in memo:continue
                if q in active:raise ValueError('cycle')
                active.add(q);stack.append((q,iter(child(nodes[q],n))));continue
            v=nodes[j];k=v[0]
            if k=='n':key=('n',v[1]);row=['n',v[1]]
            elif k=='t':
                refs=tuple(memo[a] for a in v[1]);key=('t',refs);row=['t',list(refs)]
            else:
                # Assign visible tag first at postorder encounter.
                tag=(v[1],v[2])
                if tag not in tagmap:tagmap[tag]=len(tags);tags.append(list(tag))
                t=tagmap[tag];q=memo[v[3]];key=('c',t,q);row=['c',t,q]
            if key not in ids:ids[key]=len(rows);rows.append(row)
            memo[j]=ids[key];active.remove(j);stack.pop()
    return ['A1',tags,rows,[memo[r] for r in roots]]
class Incomplete(ValueError):pass
def check(raw,limit=8_000_000,*,root_count=None,choices=None):
    if type(raw)is not bytes:raise ValueError('input type')
    if len(raw)>limit:raise Incomplete('input limit')
    try:a=json.loads(raw.decode('utf-8'))
    except (ValueError,UnicodeError,RecursionError) as e:raise ValueError('JSON') from e
    if type(a)is not list or len(a)!=4 or a[0]!='A1' or any(type(v)is not list for v in a[1:]):raise ValueError('envelope')
    tags,rows,roots=a[1:]
    if not all(type(t)is list and len(t)==2 and name(t[0]) and natural(t[1]) for t in tags):raise ValueError('tag')
    nodes=[]
    for i,r in enumerate(rows):
        if type(r)is not list or not r:raise ValueError('row form')
        if r[0]=='c':
            if len(r)!=3 or not index(r[1],len(tags)) or not index(r[2],i):raise ValueError('case backreference')
            x=tags[r[1]];nodes.append(['c',x[0],x[1],r[2]])
        else:
            if r[0] not in ('n','t'):raise ValueError('row kind')
            child(r,i);nodes.append(r)
    if not roots or not all(index(r,len(nodes)) for r in roots):raise ValueError('root')
    if root_count is not None and (type(root_count)is not int or root_count<1 or len(roots)!=root_count):raise ValueError('root count')
    if choices is not None:
        for n,alt in tags:
            count=choices.get(n)
            if type(count)is int and count>=0:count=str(count)
            if not natural(count) or (len(alt),alt)>=(len(count),count):raise ValueError('undeclared choice or ordinal out of range')
    # Re-canonicalize: exact equality eliminates duplicates, orphans, alternate topological order,
    # unused or reordered tag entries, noncanonical lexical bytes and whitespace.
    if wire(canonical(nodes,roots))!=raw:raise ValueError('noncanonical table')
    return a
def sizes(a,cap=None):
    """With a cap, a length above it is given as cap+1, so no number grows with the unfolding."""
    _,tags,rows,roots=a
    out=[]
    for r in rows:
        if r[0]=='n':n=len(r[1])
        elif r[0]=='t':n=6+max(0,len(r[1])-1)+sum(out[j]for j in r[1])
        else:
            tag=tags[r[1]];n=len(tag[0].encode('utf-8'))+1+len(tag[1])+2+out[r[2]]
        out.append(n if cap is None else min(n,cap+1))
    return out
def expand(a,root=0,limit=8_000_000):
    """E3 visible rendering; top-level natural numeral not a JSON string; compound plain text."""
    _,tags,rows,roots=a
    if not index(root,len(roots)):raise ValueError('root position')
    lens=sizes(a,limit);j=roots[root]
    if lens[j]>limit:raise Incomplete('expanded byte limit')
    result=bytearray();stack=[j]
    while stack:
        t=stack.pop()
        if type(t)is bytes:result.extend(t);continue
        r=rows[t]
        if r[0]=='n':result.extend(r[1].encode())
        elif r[0]=='t':
            result.extend('⟨'.encode());stack.append('⟩'.encode())
            for y in reversed(r[1]):
                stack.append(y);stack.append(b',')
            if r[1]:stack.pop()
        else:
            tag=tags[r[1]]
            result.extend((tag[0]+'.'+tag[1]+'(').encode());stack.extend([b')',r[2]])
    assert len(result)==lens[j]
    return bytes(result)
def part(a,root,path):
    """Child indices zero based; case payload index 0. Return row ID, not physical identity."""
    _,tags,rows,roots=a
    if not index(root,len(roots)):raise ValueError('root position')
    j=roots[root]
    for p in path:
        r=rows[j]
        refs=r[1] if r[0]=='t' else [r[2]] if r[0]=='c' else []
        if not index(p,len(refs)):raise ValueError('path')
        j=refs[p]
    return j
def byte_bound(a):
    _,tags,rows,roots=a
    digits=lambda x:len(str(x))
    commas=lambda n:max(0,n-1)
    return (16+sum(len(wire(t))-1 for t in tags)+commas(len(tags))
      +sum(8+len(r[1]) if r[0]=='n' else 8+sum(map(digits,r[1]))+commas(len(r[1]))
       if r[0]=='t' else 7+digits(r[1])+digits(r[2]) for r in rows)
      +commas(len(rows))+sum(map(digits,roots))+commas(len(roots)))
