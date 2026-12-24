'''Refine narrow path proof of silent return, preserving prior carry-dominance proposal.'''
import pathlib,hashlib,difflib
q=pathlib.Path(__file__).resolve().parents[1];src=q/'stage/compiler/m2/machine/check_image.py';raw=src.read_text();dom=(q/'driver-dominance.py').read_text();a=dom.index('def silent_end(');b=dom.index('\ndef checked_driver(',a)
newfn='''def silent_end(body, i, where, check, answer=None):
    """No later call, every path ends, with the stated answer (or unchanged helper reply)."""
    seen, left, edges, ends = set(), [(i, False)], {}, 0
    while left:
        state = left.pop()
        if state in seen:
            continue
        seen.add(state)
        i, written = state
        require(i < len(body.code), "end without a return", **where)
        word, rest = body.code[i]
        require(word != "call", check, actual=rest, **where)
        if not word.startswith("j") and ANSWER.search(rest) and not word.startswith(("cmp", "test")):
            require(answer is not None and (word, rest) == ("movl", "$%d, %%eax" % answer), "answer at the end", **where)
            written = True
        if word in RETURNS:
            require(answer is None or written, "answer not set on a return path", **where)
            ends += 1
            continue
        targets = ([body.target(i)] if word.startswith("j") else []) + ([i + 1] if word != "jmp" else [])
        edges.setdefault(i, set()).update(targets)
        left.extend((j, written) for j in targets)
    require(ends > 0, "way without an end", **where)
    try:
        TopologicalSorter(edges).prepare()
    except CycleError:
        require(False, "way of silent return may repeat", **where)

'''
new=dom[:a]+newfn+dom[b:];(q/'driver-fixed.py').write_text(new);patch=''.join(difflib.unified_diff(raw.splitlines(True),new.splitlines(True),fromfile='a/compiler/m2/machine/check_image.py',tofile='b/compiler/m2/machine/check_image.py'));(q/'delivery/DRIVER-FIX.diff').write_text(patch)
print(hashlib.sha256(raw.encode()).hexdigest(),hashlib.sha256(new.encode()).hexdigest())
