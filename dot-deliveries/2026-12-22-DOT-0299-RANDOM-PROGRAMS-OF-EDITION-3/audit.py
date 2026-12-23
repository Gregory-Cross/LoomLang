"""Run the frozen bounded paper panel; output reproducible seed summaries."""
import csv, hashlib, itertools, json, pathlib, resource, time
from collections import Counter
from maker import make,wire,FEATURES
from model import run
from reducer import reduce_doc
from static_check import validate
ROOT=pathlib.Path('.')
MUTANTS=('add-one','sub-absolute','compare-reverse','get-first','reverse-tuple','last-rule','arm-value','hold-charged')
TARGETS=dict(zip(FEATURES,(
 'paid:literal.read','paid:local.read','let:extended','paid:tuple.form','empty-tuple','paid:case.form','equal-formation','paid:add.natural','paid:add.wrong-kind','paid:sub.natural','paid:sub.wrong-kind','paid:compare.same-width','paid:compare.different-width','paid:compare.wrong-kind','paid:length.tuple','paid:length.wrong-kind','paid:get.inside','paid:get.outside','paid:get.wrong-kind','analysis:arm','analysis:else','analysis:outside','call:plain','rule:index-0','rule:multiple-tests','self-tail','long-natural','repeat-prim','pattern:empty-payload','pattern:nested','unmatched')))
BASE_EXPECT={'form:'+x for x in ('literal','local','let','tuple','case','case_of','call','prim','length','get')}
BASE_EXPECT.update('place:'+x for x in ('entry-root','let-init','let-body','tuple-only','tuple-first','tuple-interior','tuple-last','case-payload','analysis-subject','analysis-arm','analysis-else','call-only','call-first','call-interior','call-last','callee-root','rule-body','length-operand','get-subject','get-index','add-left','add-right','sub-left','sub-right','compare-left','compare-right'))
BASE_EXPECT.update(('order:0','order:1','order:2','analysis:wrong-choice','analysis:wrong-kind','analysis:written-0','analysis:written-1'))
BASE_EXPECT.update(TARGETS.values());BASE_EXPECT.update('ending:'+x for x in ('return','unmatched','cut:work','cut:construction','cut:both','stop:before-quote','stop:hold','stop:commit','pre-entry:missing-required-grant','pre-entry:unadmitted-handle'))
ROWS=('add.natural','add.wrong-kind','call.ordinary','case.form','compare.different-width','compare.same-width','compare.wrong-kind','get.inside','get.outside','get.wrong-kind','length.tuple','length.wrong-kind','literal.read','local.read','sub.natural','sub.wrong-kind','top.entry','tuple.form')
BASE_EXPECT.update('paid:'+x for x in ROWS);BASE_EXPECT.update('row:'+x for x in ROWS)
def signature(a):return (a['status'],a['result'],a['detail'],a['paid'])
def main():
    start=time.monotonic(); reach=Counter(); pairs=Counter(); endings=Counter(); aims=Counter(); static=Counter(); first={}
    digest=hashlib.sha256();maxlen=0;maxevents=0;cap=0;profile=Counter()
    for seed in range(10000):
        d,e=make(seed);b=wire(d)
        assert b==wire(make(seed)[0])
        check=validate(d,b);static[check]+=1
        profile[d['context']['descriptors']['profile']]+=1
        a=run(d);status=a['status'];r=a['reach'];cap+=status=='cap'
        endings[status]+=1;aims[e,status]+=1;maxlen=max(maxlen,len(b));maxevents=max(maxevents,len(a['events']))
        digest.update(len(b).to_bytes(4,'big'));digest.update(b)
        reach.update(r);pairs.update(itertools.combinations(sorted(r),2))
        for m in MUTANTS:
            if m not in first:
                z=run(d,m)
                if signature(a)!=signature(z):
                    first[m]={'seed':seed,'original':signature(a),'alternative':signature(z),'document_sha256':hashlib.sha256(b).hexdigest()}
    dt=time.monotonic()-start;rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    universe=sorted(set(reach)|BASE_EXPECT)
    with open('REACH.tsv','w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['feature','executed-documents'])
        w.writerows((k,reach[k]) for k in universe)
    rowpairs=list(itertools.combinations(universe,2));mid=len(rowpairs)//2
    for suffix,part in [('A',rowpairs[:mid]),('B',rowpairs[mid:])]:
        with open('PAIRS-'+suffix+'.tsv','w') as f:
            w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['feature1','feature2','executed-documents'])
            w.writerows((a,b,pairs[a,b]) for a,b in part)
    pair_tests=Counter();miss=[]; singles=0
    for f in FEATURES:
        d,_=make(0,[f],ending='return');validate(d,wire(d));a=run(d);singles+=TARGETS[f] in a['reach']
    for f,g in itertools.combinations(FEATURES,2):
        d,_=make(0,[f,g],ending='return');validate(d,wire(d));a=run(d);ok=all(TARGETS[x] in a['reach'] for x in (f,g));pair_tests[ok]+=1
        if not ok:miss.append([f,g])
    d,_=make(77,['tuple','add'],ending='return');z=reduce_doc(d,lambda x:'paid:add.natural' in x['reach'] and x['status']=='return')
    assert len(wire(z))<len(wire(d))
    for name,doc in [('REDUCE-BEFORE.json',d),('REDUCE-AFTER.json',z)]:ROOT.joinpath(name).write_bytes(wire(doc))
    reduced={'property':'return and paid:add.natural','before_bytes':len(wire(d)),'after_bytes':len(wire(z)),'before_events':len(run(d)['events']),'after_events':len(run(z)['events'])}
    result={'seeds':[0,9999],'static':dict(static),'profiles':dict(profile),'endings':dict(endings),'aim_actual':[[i,j,v] for (i,j),v in sorted(aims.items())],'max_document_bytes':maxlen,'max_events':maxevents,'cap_reached':cap,'elapsed_seconds':dt,'peak_rss_kib':rss,'stream_sha256':digest.hexdigest(),'rows_paid':{r:reach['paid:'+r] for r in ROWS},'reach_features':len(universe),'unreached_features':[x for x in universe if not reach[x]],'pairs_total':len(universe)*(len(universe)-1)//2,'pairs_reached':len(pairs),'targets_single_reached':singles,'targets_pairs_reached':pair_tests[True],'targets_pairs_missing':miss,'reducer':reduced}
    ROOT.joinpath('SUMMARY.json').write_text(json.dumps(result,indent=2)+'\n')
    ROOT.joinpath('ALTERNATIVES.json').write_text(json.dumps(first,indent=2)+'\n')
    print(json.dumps(result,indent=2));print('alternatives',list(first));assert cap==0
if __name__=='__main__':main()
