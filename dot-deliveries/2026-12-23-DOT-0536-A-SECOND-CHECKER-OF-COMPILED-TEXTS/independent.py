"""Page-derived checks: necessary conditions only, UNKNOWN is not ACCEPT.

No emitter/checker imports. Uses the C helper names in RUNTIME.md.
This intentionally has no guessed serialization for the image or subject digest.
"""
import re
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:(?:\\.)|[^\'\\])*\'|/\*.*?\*/|//[^\n]*|[A-Za-z_]\w*|[0-9]+|\S', re.S)
HELPERS = frozenset(('a1_step','a1_tail','a1_open','a1_receive','a1_close',
                    'a1_bind','a1_enter','a1_select','a1_release','a1_return',
                    'a1_jump','a1_move','a1_project','a1_abandon'))
GUARDED = frozenset(('a1_step','a1_tail','a1_open','a1_receive','a1_bind',
                    'a1_enter','a1_select','a1_jump'))
def tokens(s):
    return [m.group() for m in TOKEN.finditer(s)
            if not m.group().startswith(('/*','//'))]

def calls(t):
    for i,w in enumerate(t[:-1]):
        if w not in HELPERS or t[i+1]!='(':
            continue
        d=1; args=[[]]; j=i+2
        while j<len(t) and d:
            x=t[j]; j+=1
            if x in ('(','[','{'): d+=1
            if x in (')',']','}'): d-=1
            if not d: break
            if d==1 and x==',': args.append([])
            else: args[-1].append(x)
        if d: raise ValueError('unclosed helper call')
        yield i,j,w,args

def inspect(text):
    """Return REJECT for demonstrated page-level faults, otherwise UNKNOWN."""
    t=tokens(text)
    try: found=list(calls(t))
    except ValueError as e: return 'REJECT',str(e)
    if not found: return 'UNKNOWN','no helper calls: image and syntax not established'
    for i,j,w,args in found:
        if w=='a1_release' and args and args[-1] not in (['true'],['false']):
            return 'REJECT','K13/K18: release flag is neither prescribed literal'
        if w=='a1_jump':
            # K15: the jump must be paid by a1_tail at same site and return to body.
            prior=[(u,v) for p,q,u,v in found if p<i and u in ('a1_tail','a1_step','a1_jump')]
            if not prior or prior[-1]!=('a1_tail',args):
                return 'REJECT','K6/K15: preceding payment is not same-site tail'
            if t[j:j+20].count('goto') and 'body' not in t[j:j+20]:
                return 'REJECT','K15: jump not to body'
    # Verify exact string prefix when a string in a cell-name helper can be identified.
    # The pages do not say all three other helper names, so never infer compliance.
    for x in t:
        if x.startswith('"full destination') and not x.startswith('"full destination '):
            return 'REJECT','K21: short diagnostic string'
    return 'UNKNOWN','page conditions checked; image/subject/body grammar and control coverage unbound'
if __name__=='__main__':
    import pathlib,sys
    for path in sys.argv[1:]:
        print(path,*inspect(pathlib.Path(path).read_text()))
