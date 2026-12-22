"""Check independently written hand derivations against the author desk model."""
import argparse
from hashlib import sha256
from pathlib import Path
import json

from model import Desk, write

def normalize(v):
    if isinstance(v,int):
        return v
    if v[0]=='tuple':
        return ['tuple',*(normalize(x) for x in v[1])]
    if v[0]=='case':
        return [v[1],v[3],normalize(v[4])]
    raise ValueError(v)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('second_dir',type=Path)
    args=ap.parse_args()
    path=args.second_dir
    exact=[]
    issues=[]
    for ent in json.loads((path/'PREDICTIONS.json').read_text(encoding='utf-8')):
        dfile=path/(ent['start']+'.json')
        if sha256(dfile.read_bytes()).hexdigest()!=ent['sha256']:raise ValueError('hand fixture changed')
        d=json.loads(dfile.read_text(encoding='utf-8'))
        o=Desk(d,'ordinary').run(); l=Desk(d,'linked-exact').run()
        want=ent['ordinary'];actual=o.get('projection')
        if 'return' in want:
            expected={'return':normalize(want['return'])}
        elif 'tool_error_before_entry' in want:
            expected={'status':'tool-error'};actual={'status':o['status']}
        elif want['stop'].startswith('controlled host'):
            expected={'host_stop':d['context']['schedule']['cause']}
        else:
            expected={'stop':want['stop']}
        from_event=[]
        for e in o.get('events',[]):
            if e['terminal']!='commit':continue
            a,k,v=e['key']
            s='entry' if e['kind']=='entry' else f'{a}.{k}@{v}'
            from_event.append([s,e['debit']])
        pair=l.get('selected')
        expected_pair=[ent['selected_debit'],ent['available_at_sample']]
        actual_pair=[pair['debit'],pair['available']] if pair else [None,None]
        origin=o.get('outcome',{}).get('key')
        otext=None if not origin else f'{origin[0]}.{origin[1]}@{origin[2]}'
        wanted_site=want.get('first_unpaid_or_bound_site_private')
        if actual!=expected or o['commits']!=ent['paid_steps'] or expected_pair!=actual_pair or from_event!=ent['event_order_with_debits'] or (wanted_site and wanted_site!=otext):
            issues.append(dict(id=ent['start'],actual=actual,expected=expected,counts=[o['commits'],ent['paid_steps']],
                               actual_pair=actual_pair,expected_pair=expected_pair,wanted_site=wanted_site,got_site=otext,
                               got_events=from_event,expected_events=ent['event_order_with_debits']))
        else:
            exact.append(dict(id=ent['start'],sha256=ent['sha256'],ordinary=actual,paid=o['commits'],selected=actual_pair,
                              record_steps=len(from_event),binder_notes=ent['note']))
    write('CROSS-CHECK.json',dict(matches=exact,issues=issues))
    print(f'separately derived model controls {len(exact)} match, {len(issues)} discrepancies')
    if issues: print(json.dumps(issues,indent=2))
if __name__=='__main__':main()
