from replay import bank_rows,expected,getdir,D
from retention import final_role
import json
from collections import Counter
def read_keep():
    return [json.loads(l) for p in sorted(D.glob('KEEP-*.jsonl')) for l in p.read_text().splitlines()]
def feat(row,tab):
    a=row['answer'];i=row['id'];bank=row['bank'];S=set()
    if bank=='0281':
        end=a['end'];base=i.rsplit('-',1)[0]
        if end=='return':
            for k in a['rows']:S.add('paid-row:'+k)
            if base.startswith('P'):
                t=tab[base];S.add('outer-role:'+str(t['outer'])+':'+str(t['place']));S.add('inner-form:'+str(t['inner']))
            else:S.add('supplement:'+base)
        elif end=='B14':S.add('B14:'+base)
        else:
            e=a['events'][-1]
            S.add('cut-row:'+end+':'+e['row']+':'+str(e['request'][1] is None))
            # Every stop context class gets a representative independent of exact row/request.
            for p in final_role(row['doc'],e['site']):S.add('cut-role:'+end+':'+p)
    else:
        S.add('rule-family:'+a['family'])
        for l in a['trace']:
            if l[0]=='E' and any(l[8]):S.add('paid-row:'+l[6])
            if l[0]=='M':
                status=l[7] if isinstance(l[7],str) else l[7][2]
                S.add('match-status:'+status)
                S.add('chosen-rule:'+str(l[10]))
                S.add('attempt-count:'+str(len(l[9])))
                for t in l[9]:
                    if t[1] is not None:S.add('first-mismatch:'+':'.join(map(str,t[1])))
        if 'failure' in a['terminal']:
            args=a['terminal']['failure']['payload']['arguments']
            S.add('failure-arity:'+str(len(args)))
            if len(args)>1 and len(set(map(str,args)))<len(args):S.add('failure-duplicate-args')
    return S
def main():
    src={(r['bank'],r['id']):r for r in bank_rows()}
    keep=read_keep();tab={t['name']:t for t in json.loads((getdir('0281')/'TABLE.json').read_bytes())}
    keys=[(r['bank'],r['id']) for r in keep]
    ff={k:feat(src[k],tab) for k in keys};U=set().union(*ff.values());uncovered=set(U);chosen=[]
    while uncovered:
        k=min(keys,key=lambda k:(-len(ff[k]&uncovered),len(src[k]['data']),k))
        assert ff[k]&uncovered;chosen.append(k);uncovered-=ff[k]
    count=Counter(x for k in chosen for x in ff[k])
    for k in list(reversed(chosen)):
        if all(count[x]>1 for x in ff[k]):
            chosen.remove(k)
            for x in ff[k]:count[x]-=1
    assert set(count)==U and min(count.values())>=1
    assert all(any(count[x]==1 for x in ff[k]) for k in chosen)
    result=[]
    for k in sorted(chosen):
        r=src[k];e=expected(r,'ordinary')
        result.append(dict(bank=k[0],id=k[1],features=sorted(ff[k]),private_features=sorted(x for x in ff[k] if count[x]==1),outcome=e['outcome'],paid=e['paid'],commits=e['commits']))
    (D/'QUICK-SUITE.json').write_text(json.dumps({'docs':len(result),'obligations':len(U),'entries':result},indent=1)+'\n')
    # Independent review: both observers all B14, then core features greedily, fill with diverse retained docs.
    obs=('ordinary','linked-exact');review=[];covered=set();represented=set();oc=Counter()
    def add(k,o):
        if (k,o) not in review:
            review.append((k,o));oc[o]+=1;covered.update(ff[k]);represented.add(k)
    b14=[k for k in chosen if expected(src[k],'ordinary')['outcome']=='B14']
    assert len(b14)==10
    for k in sorted(b14):
        for o in obs:add(k,o)
    remain=set(chosen)-represented
    while remain and len(review)<100:
        k=min(remain,key=lambda k:(-len(ff[k]-covered),len(src[k]['data']),k));remain.remove(k)
        add(k,min(obs,key=lambda o:(oc[o],o)))
    if len(review)<100:
        # Need more class variety; choose previously unrepresented tests, not repeated purchases.
        for k in sorted(set(keys)-represented,key=lambda k:(len(src[k]['data']),k)):
            if len(review)==100:break
            add(k,min(obs,key=lambda o:(oc[o],o)))
    assert len(review)==len(set(review))==100
    out=[]
    for k,o in review:
        e=expected(src[k],o);out.append({'bank':k[0],'id':k[1],'observer':o,'expected':e,'doc_file':src[k]['doc_file'],'doc_line':src[k]['doc_line']})
    (D/'REVIEW-100.json').write_text(json.dumps({'runs':100,'observers':dict(oc),'feature_coverage':len(covered),'total_core_features':len(U),'proposed_not_run_by_reviewer':True,'entries':out},ensure_ascii=False,indent=1)+'\n')
    print('Quick suite docs',len(result),'features',len(U),'review sample',len(review),'covers',len(covered),'features',dict(oc))
if __name__=='__main__': main()
