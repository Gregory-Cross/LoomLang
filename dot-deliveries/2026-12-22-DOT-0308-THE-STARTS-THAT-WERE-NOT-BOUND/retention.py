"""Finite diagnostic deduplication under the frozen coverage classes."""
from replay import bank_rows,getdir,expected,sha,D
import json,re
from collections import defaultdict,Counter
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def pos(xs,i):
    return 'singleton' if len(xs)==1 else 'first' if i==0 else 'last' if i==len(xs)-1 else 'interior'
def final_role(doc,site):
    d,s=site.split('.',1);defs=doc['program']['definitions'];f=defs[d];ss=f['sites']
    if s=='entry':return 'top-entry'
    roles=[]
    if f.get('root')==s:roles.append('entry-root' if d==doc['program']['entry'] else 'plain-callee-root')
    if any(r['body']==s for r in f.get('rules',[])):roles.append('ruled-body-root')
    for p,node in ss.items():
        op=node[0]
        if op=='let':
            if node[1]==s:roles.append('let-init')
            if node[2]==s:roles.append('let-body')
        elif op=='call':
            v='ruled' if 'rules' in defs[node[1]] else 'plain'
            for i,z in enumerate(node[2]):
                if z==s:roles.append(v+'-arg-'+pos(node[2],i))
        elif op=='tuple':
            for i,z in enumerate(node[1]):
                if z==s:roles.append('tuple-field-'+pos(node[1],i))
        elif op=='case':
            if node[3]==s:roles.append('case-payload')
        elif op=='case_of':
            if node[1]==s:roles.append('analysis-subject')
            for i,(_,z) in enumerate(node[3]):
                if z==s:roles.append('analysis-arm-'+pos(node[3],i))
            if node[4]==s:roles.append('analysis-else')
        elif op=='prim':
            if node[2][0]==s:roles.append(node[1]+'-left')
            if node[2][1]==s:roles.append(node[1]+'-right')
        elif op=='length':
            if node[1]==s:roles.append('length-operand')
        elif op=='get':
            if node[1]==s:roles.append('get-subject')
            if node[2]==s:roles.append('get-index')
    assert roles,(s,ss)
    return roles
def shape(v):
    if type(v)==int:return 'natural'
    if v is None:return None
    if isinstance(v,str):return re.sub(r'(?<![.\w])\d+', '#',v)
    if isinstance(v,list):
        if v and v[0]=='case':return ['case',v[1],v[2],shape(v[3])]
        if v and v[0]=='tuple':return ['tuple',*[shape(x) for x in v[1:]]]
        return [shape(x) for x in v]
    if isinstance(v,dict):return {k:shape(x) for k,x in v.items()}
    raise ValueError(v)
def trace_shape(a):
    out=[]
    for l in a['trace']:
        k=l[0]
        if k=='E':
            # Preserve exact row, request/debit, event chronology and witness ordinals.
            out.append(l[:12]+[shape(l[12])])
        elif k=='M':
            attempts=[[p[0],p[1],[[name,shape(v)] for name,v in p[2]]] for p in l[9]]
            out.append(l[:8]+[shape(l[8]),attempts]+l[10:])
        elif k=='L':out.append(l[:6]+[shape(l[6])]+l[7:])
        elif k=='A-select':out.append(l[:7]+[shape(l[7])]+l[8:])
        elif k=='A-enter':out.append(l)
        else:raise ValueError(k)
    t=a['terminal']
    if 'result' in t:ts=['return',shape(t['result'])]
    elif 'failure' in t:ts=['failure',t['failure']['payload']['definition'],shape(t['failure']['payload']['arguments']),t['site']]
    else:ts=['stop',t['stop'],t['site']]
    return a['family'],out,ts
def signature(r,tab):
    a=r['answer'];b=r['bank'];i=r['id']
    if b=='0282':
        return ['0282-rule-family',*trace_shape(a)]
    base=i.rsplit('-',1)[0];end=a['end']
    if end in ('return','B14'):
        if base in tab:
            q=tab[base];return ['0281-B14-pair' if end=='B14' else '0281-pair-full',q['outer'],q['place'],q['inner']]
        return ['0281-B14-supplement' if end=='B14' else '0281-supplement-full',base]
    assert end in ('work','construction')
    e=a['events'][-1];assert e['outcome']==end
    return ['0281-stop',end,e['row'],e['request'],e['deficit'],[v['row'] for v in a['events'][:-1]],final_role(r['doc'],e['site'])]
def main():
    rows=bank_rows();tab={r['name']:r for r in json.loads((getdir('0281')/'TABLE.json').read_bytes()) if r['status']!='IMPOSSIBLE'}
    by=defaultdict(list)
    for r in rows:by[canonical(signature(r,tab))].append(r)
    kept=[];cc=defaultdict(Counter)
    for sign,members in sorted(by.items()):
        # smallest exact source line; lexical bank/id tie-break; class signatures are never chosen by outcome.
        members.sort(key=lambda r:(len(r['data']),r['bank'],r['id']))
        win=members[0];sig=json.loads(sign);kind=sig[0]
        ex=expected(win,'ordinary');lx=expected(win,'linked-exact')
        e={'class_sha256':sha(sign.encode()),'kind':kind,'signature':sig,'bank':win['bank'],'id':win['id'],'source_file':win['doc_file'],'source_line':win['doc_line'],
           'source_bytes':len(win['data']),'source_sha256':sha(win['data']),'expected_end':ex['outcome'],'expected_projection':ex['projection'],'paid':ex['paid'],'commits':ex['commits'],
           'linked_expected':lx['projection'],'equivalent_members':[{'bank':r['bank'],'id':r['id']} for r in members]}
        kept.append(e);cc[kind]['kept']+=1;cc[kind]['input']+=len(members)
    assert sum(v['input'] for v in cc.values())==1315 and sum(v['kept'] for v in cc.values())==len(kept)
    assert len({r['class_sha256'] for r in kept})==len(kept)
    covered={(r['bank'],r['id']) for k in kept for r in k['equivalent_members']}
    assert len(covered)==1315
    # Each chunk's size measured dynamically; no metadata file exceeds 220KiB.
    chunk=b'';n=0
    for k in sorted(kept,key=lambda r:(r['bank'],r['id'])):
        b=(canonical(k)+'\n').encode()
        if chunk and len(chunk)+len(b)>210000:
            n+=1;(D/f'KEEP-{n:02}.jsonl').write_bytes(chunk);chunk=b''
        chunk+=b
    if chunk:n+=1;(D/f'KEEP-{n:02}.jsonl').write_bytes(chunk)
    report={'input':len(rows),'kept':len(kept),'omitted':len(rows)-len(kept),'by_kind':cc,'chunks':n}
    (D/'RETENTION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
