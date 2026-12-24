"""Non-adversarial accounting consistency on fully paid ordinary records only.
Not a semantic verifier or a source identity/authentication test.
"""
import hashlib
import json

MAX_LINE = 8 * 1024 * 1024

class Incomplete(ValueError):
    pass

def pair(x):
    if type(x) is not list or len(x) != 2 or any(type(z) is not int or z < 0 for z in x):
        raise Incomplete('pair is not two nonnegative integers')
    return tuple(x)

def number(x):
    if type(x) is not int or x < 0:
        raise Incomplete('invalid counter')
    return x

def unique(items):
    result = {}
    for key, val in items:
        if key in result:
            raise Incomplete('duplicate field')
        result[key] = val
    return result

def check(stream, grant, expected=None):
    """`stream` is a binary file. Returns aggregate consistency statistics only."""
    left = pair(grant)
    initial = left
    count = total = event_count = structure_count = 0
    paid = (0, 0)
    final = False
    digest = hashlib.sha256()
    max_line = 0
    while True:
        raw = stream.readline(MAX_LINE+1)
        if not raw:
            break
        if len(raw)> MAX_LINE or not raw.endswith(b'\n'):
            raise Incomplete('line cap or incomplete line')
        if final:
            raise Incomplete('data after projection')
        digest.update(raw)
        count += 1
        total += len(raw)
        max_line=max(max_line,len(raw))
        try:
            row=json.loads(raw, object_pairs_hook=unique)
            if type(row) is not dict or row.get('observer') != 'ordinary':
                raise Incomplete('unsupported observer or shape')
            kind=row['kind']
            if kind=='private-event':
                if row.get('phase') != 'Commit' or 'commit' not in row.get('terminal',{}) or 'stop' in row.get('terminal',{}):
                    raise Incomplete('only fully committed unstopped events supported')
                q=pair(row['requested'])
                d=pair(row['event_debit'])
                if d!=q or d[0]==0 or pair(row['initial'])!=initial or pair(row['balances_before'])!=left:
                    raise Incomplete('inconsistent paid event')
                if number(row['committed_prefix_before'])!=event_count or number(row['committed_prefix_after'])!=event_count+1:
                    raise Incomplete('inconsistent event counter')
                left=tuple(x-y for x,y in zip(left,d))
                paid=tuple(x+y for x,y in zip(paid,d))
                if min(left)<0 or pair(row['settled'])!=left or pair(row['committed_pair'])!=paid:
                    raise Incomplete('inconsistent balances')
                event_count+=1
            elif kind=='private-structure':
                structure_count+=1 # unpriced control only, semantics not checked
            elif kind=='public-projection':
                p=row['projection']
                if event_count==0 or type(p) is not dict or 'result' not in p or 'stop' in p or 'failure' in p:
                    raise Incomplete('unsupported ending')
                if expected is not None and (type(expected) is not type(p['result']) or expected!=p['result']):
                    raise Incomplete('result differs from provided expected value')
                final=True
            else:
                raise Incomplete('unsupported line kind')
        except (KeyError,TypeError,ValueError,UnicodeError) as exc:
            raise Incomplete(f'line {count}: {type(exc).__name__}: {exc}') from exc
    if not final:
        raise Incomplete('missing final projection')
    return {'status':'ACCOUNTING CONSISTENT ONLY','lines':count,'bytes':total,'events':event_count,'structure':structure_count,'paid':paid,'remaining':left,'max_line_bytes':max_line,'sha256':digest.hexdigest()}
