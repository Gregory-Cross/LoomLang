import json,sys,os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk
b=json.load(open(sys.argv[1])); ok=0; bad=0
for r in b['reports']:
    raw=json.dumps(r['offer'],ensure_ascii=False).encode()
    a,_=desk.answer(raw,r['observer']); g=a.get('line')==r['expected_line']; ok+=g; bad+=not g
    if not g: print(r['offer']['start'],a.get('line',a),r['expected_line'])
for r in b['interruptions']:
    a,M=desk.answer(json.dumps(r['offer'],ensure_ascii=False).encode(),r['observer'])
    if hasattr(desk,'render'): line=desk.render(M)[-1]
    else: line=desk.dump({'batch':M.D.batch,'start':M.D.start,'observer':M.observer,'kind':'public-projection','projection':a['projection'],'private_projection_accesses':a['projection_accesses']})
    s=[f for f in a['facts'] if 'stop' in f and f['line']=='event'][-1]
    rel=[x[1] for x in s['fragments'] if x[0]=='Release']
    g=line==r['expected_projection_line'] and s['stop']==r['terminal_stop'] and rel==r['full_hold_released']; ok+=g; bad+=not g
    if not g: print(r['offer']['start'],line,r['expected_projection_line'],s['stop'],r['terminal_stop'],rel,r['full_hold_released'])
print('byte cases agree',ok,'differ',bad)
