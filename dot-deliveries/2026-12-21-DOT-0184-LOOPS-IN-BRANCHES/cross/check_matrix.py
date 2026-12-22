"""Independent finite matrix audit, no candidate evaluator execution."""
from collections import Counter
import csv
import itertools
from pathlib import Path
import sys

from audit_model import Replay, encode, read_document
from check_delivery import depth_facts, disagreements, expected


FRAME=('lets-only','NO_BRANCH','NO_ELSE','NO_LET','NO_NESTED','NO_ROOT','ANY_CHOSEN_LAST',
       'REUSE_OTHER','INIT_LAST','SUBJECT_LAST','TUPLE_LAST','PAYLOAD_LAST','ARG_LAST','PRIMITIVE_LAST',
       'GET_LAST','LENGTH_LAST')
VALUE={'WRITE_ARGUMENTS_IN_PLACE':'argument-overwrite','OVERWRITE_INNER_BRANCH':'overwrite-inner',
       'OVERWRITE_OUTER_BINDER':'overwrite-outer','STALE_ALTERNATING_BRANCH':'stale-branch',
       'DROP_ALIASED_ARGUMENT':'drop-aliased-slot','DISCARD_PENDING_LET':'discard-join',
       'DUPLICATE_ARGUMENT_WITNESS':'coalesce-witness','VISITS_PER_ACTIVATION':'reset-visits',
       'REUSE_LOGICAL_ACTIVATION':'reuse-logical-activation','REUSE_OTHER_AS_SELF':'retarget-other'}

# The intersection of any two listed witness sets must be empty; this is a
# directly inspectable packing lower bound for the complete measured matrix.
PROOF={
    'ARG_LAST':'T08-arguments-direct-2', 'INIT_LAST':'T04-let-join-2',
    'LENGTH_LAST':'T09-operands-length-2', 'NO_ELSE':'T01-else-2', 'NO_ROOT':'T03-root-2',
    'OVERWRITE_INNER_BRANCH':'T11-handoff-63', 'PAYLOAD_LAST':'T07-payload-2',
    'REUSE_OTHER_AS_SELF':'T10-other-2', 'SUBJECT_LAST':'T05-subject-2',
    'TUPLE_LAST':'T06-field-2', 'GET_LAST':'T09-operands-get-index-2',
    'PRIMITIVE_LAST':'T09-operands-left-2',
}


def run(root):
    rows={x['document']:{k:v for k,v in x.items() if k!='document'}
          for x in csv.DictReader((root/'MUTATION-MATRIX.tsv').open(), delimiter='\t')}
    cols=set(next(iter(rows.values())))
    assert len(rows)==34 and len(cols)==28 and all(set(x)==cols for x in rows.values())
    hits={f:{k for k,v in rows.items() if v[f] not in ('same','CAPPED')} for f in cols}
    lower={m:hits[m] for m in PROOF}
    assert all(lower[m] for m in PROOF)
    assert all(a.isdisjoint(b) for a,b in itertools.combinations(lower.values(),2))
    assert all(doc in hits[m] for m,doc in PROOF.items())
    assert all(set(PROOF.values()) & witness for witness in hits.values())
    counts=Counter(c.split('+')[0] for r in rows.values() for c in r.values())
    failures=[]; fc=0; vc=0; ambiguity=[]; robust_missing=[]
    for label,r in rows.items():
        d=read_document(root/'documents'/'compact'/(label+'.json'))[0]
        q=Replay(d).run(trace=True)
        t=q.pop('events');q.pop('structure_history')
        original=depth_facts(d,t,'baseline')
        for fault in FRAME:
            f=depth_facts(d,t,fault)
            effect=(f['max_frames'],f['reuse'])!=(original['max_frames'],original['reuse'])
            if effect!=('frame-instrument' in r[fault].split('+')):
                failures.append([label,fault,f,r[fault]])
            fc+=1
        for fault,method in VALUE.items():
            effect=Replay(d,mutation=method).run(trace=fault=='VISITS_PER_ACTIVATION')
            if fault=='VISITS_PER_ACTIVATION':
                wrong=[e for e in effect['events'] if [*e['site'],e['visit']]==d['selection'] and e['ordinal'] is not None]
                if len(wrong)>1:
                    ambiguity.append(label)
                    # Author makes its deliberate malformed observer last-match.
                    # This is not an A3b normal behavior; first-match would also
                    # encounter duplicate identifiers. Visit 2 is a robust test.
                    effect['sample']={'debit':wrong[-1]['debit'],'available':wrong[-1]['after']}
                if not wrong and q['sample']['debit']!=[0,0]:robust_missing.append(label)
            for field,key in [('ordinary','result'),('linked-exact','linked')]:
                if (expected(effect)[key]!=expected(q)[key])!=(field in r[fault].split('+')):
                    failures.append([label,fault,field,expected(effect)[key],r[fault]])
            vc+=1
    sampled=read_document(root/'AMPLIFIED-FAULTS.json')[0]
    amplified={}
    for fault,r in sampled.items():
        n=r['n'];fname=r['document']
        d=read_document(root/'documents'/'compact'/(fname+'-2.json'))[0]
        d['grant']=dict(zip(('W','C'),r['grant']))
        d['admissions'][d['offered'][0]]='n'+str(n)
        assert n in (1,2) and d['pool']['n'+str(n)]==n
        ac,mc=Replay(d).run(),Replay(d,mutation=VALUE[fault]).run()
        for expected_r,actual_r in [(r['base'],ac),(r['mutant'],mc)]:
            facts={**expected(actual_r),'bad_assignment_count':actual_r['bad_assignments']}
            diff=disagreements(facts,expected_r)
            if diff:failures.append([fname,fault,'amplified',diff])
        amplified[fault]={'base':expected(ac)['result'],'changed':expected(mc)['result'],
            'base_sample':ac['sample'],'changed_sample':mc['sample'],'bad_assignment_count':mc['bad_assignments']}
    out={'matrix_shape':[len(rows),len(cols)],'classification_counts':dict(counts),
         'frame_marker_checks':fc,'value_observer_checks':vc,'amplified_checks':amplified,
         'visit_reset_ambiguous_matching_rows':ambiguity,'visit_reset_robust_missing_selection':robust_missing,
         'lower_bound_disjoint_witness_sets':{m:sorted(k) for m,k in lower.items()},
         'matching_cover':PROOF,'disagreements':failures}
    print(encode(out))
    assert not failures, len(failures)


if __name__=='__main__':run(Path(sys.argv[1]))
