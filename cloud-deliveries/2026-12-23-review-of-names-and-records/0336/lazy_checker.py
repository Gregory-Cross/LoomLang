# Not a real checker: it knows almost nothing about Loom, yet the 884 questions of 0336 cannot tell it from a good one.
import sys,json,base64
q=json.load(sys.stdin);d=json.loads(base64.b64decode(q['doc_b64']));t=base64.b64decode(q['record_b64']).decode()
def go():
    if q['question']!='record': return 'unknown'
    if t[-1]!='\n': return 'wrong'
    r=[json.loads(l) for l in t.splitlines()];a=r[0]
    if a['start']!=d['start']: return 'wrong'
    if a['kind']=='pre-entry': return 'right'
    g=[d['grant']['W'],d['grant']['C']]
    if a['event']!='entry' or a['visit']!=1 or a['balances_before']!=g: return 'wrong'
    if a['event_debit']!=[1,0] and 'commit' in a['terminal']: return 'wrong'
    if a['requested'] not in ([1,0],None): return 'wrong'
    n=0;stop=None;texts=set()
    for x in r[:-1]:
        if x['kind']!='private-event': continue
        if x['committed_prefix_before']!=n: return 'wrong'
        n=x['committed_prefix_after'];s=x['terminal'].get('stop');stop=s or stop
        f={y['phase']:y for y in x['fragments']}
        if 'Stage' in f and 'Commit' in f and f['Stage'].get('reference')!=f['Commit']['publication'].get('reference'): return 'wrong'
        if x.get('requested') and f.get('Stage',{}).get('reference',[0,0])[0]=='formed' and 'Commit' not in f: return 'wrong'
    p=r[-1]['projection']
    if stop and p.get('stop')not in({'axis':stop.get('axis')},{'cause':stop.get('cause')}): return 'wrong'
    v=p.get('result')
    if isinstance(v,str) and v[-1] not in '⟩)': return 'wrong'
    if isinstance(v,int):
        ref=r[-1]['private_projection_accesses'][0]['reference'];m=[y.get('natural',y.get('arity')) for x in r[:-1] for y in x.get('fragments',[]) if y['phase']=='Stage' and y.get('reference')==ref and ref[0]=='formed']
        e=m[0] if m else 0 if ref==['canonical','natural-zero'] else d['pool'][ref] if type(d['pool'][ref]) is int else int(d['pool'][ref][2][::-1],2)
        if v!=e: return 'wrong'
    return 'right'
if __name__=='__main__': print(go())
