"""The list of A-e.5: check it, compare it, unfold it, and make it from the text of an older record. Nothing here unfolds a list unless asked.
  check(blocks, roots, choices) -> None or what is wrong       size(blocks, root) -> length of the old text, without writing it
  text(blocks, root) -> the old text                           from_text(t, choices) -> (blocks, root)"""
import json, re, sys
sys.setrecursionlimit(100000); getattr(sys, 'set_int_max_str_digits', int)(0)
def kids(b): return b[1] if b[0] == 'tuple' else [b[4]] if b[0] == 'case' else []
def check(blocks, roots, choices):
    isnat = lambda x: type(x) is int and x >= 0
    if not blocks: return 'empty list'
    seen = set()
    for i, b in enumerate(blocks):
        if type(b) is not list or not b: return 'entry %d is no entry' % i
        good = (b[0] == 'natural' and len(b) == 2 and isnat(b[1]) or b[0] == 'tuple' and len(b) == 2 and type(b[1]) is list or
                b[0] == 'case' and len(b) == 5 and type(b[1]) is str and choices.get(b[1]) == b[2] and isnat(b[3]) and b[3] < b[2])
        if not good: return 'entry %d is malformed' % i
        if not all(isnat(k) and k < i for k in kids(b)): return 'entry %d names a later place' % i
        key = json.dumps(b)
        if key in seen: return 'entry %d stands twice' % i
        seen.add(key)
    # the walk that defines the order: an entry is finished after its parts, and the next one finished is the next one in the list
    done = 0
    for r in roots:
        if not isnat(r) or r >= len(blocks): return 'a root is no place'
        todo = [(r, 0)]
        while todo:
            i, k = todo.pop()
            if i < done: continue
            ks = kids(blocks[i])
            while k < len(ks) and ks[k] < done: k += 1
            if k < len(ks): todo += [(i, k + 1), (ks[k], 0)]
            elif i != done: return 'entry %d is out of order' % i
            else: done += 1
    return None if done == len(blocks) else 'entry %d is reached by nothing' % done
def size(blocks, root):
    n = []
    for b in blocks: n.append(len(str(b[1])) if b[0] == 'natural' else 2 + sum(n[k] for k in b[1]) + max(0, len(b[1]) - 1) if b[0] == 'tuple' else len(b[1]) + 1 + len(str(b[3])) + 2 + n[b[4]])
    return n[root]
def text(blocks, root):
    n = []
    for b in blocks: n.append(str(b[1]) if b[0] == 'natural' else '⟨' + ','.join(n[k] for k in b[1]) + '⟩' if b[0] == 'tuple' else '%s.%d(%s)' % (b[1], b[3], n[b[4]]))
    return n[root]
def from_text(t, choices):
    "t: the member result of an older record, a number or a text"
    blocks, index = [], {}
    def put(b):
        k = json.dumps(b)
        if k not in index: index[k] = len(blocks); blocks.append(b)
        return index[k]
    if type(t) is int: return [['natural', t]], 0
    tok = re.findall(r'\d+|[^\W\d]\w*|.', t); stack = [[]]
    i = 0
    while i < len(tok):
        x = tok[i]
        if x == '⟨': stack.append([])
        elif x == '⟩': f = stack.pop(); stack[-1].append(put(['tuple', f]))
        elif x == ')': f = stack.pop(); stack[-1].append(put(['case', f[0], choices[f[0]], f[1], f[2]]))
        elif x == ',': pass
        elif x.isdigit(): stack[-1].append(put(['natural', int(x)]))
        else: stack.append([x, int(tok[i + 2])]); i += 3
        i += 1
    return blocks, stack[0][0]
