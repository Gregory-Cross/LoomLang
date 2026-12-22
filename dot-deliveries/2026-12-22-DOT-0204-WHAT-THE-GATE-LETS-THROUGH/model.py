"""Abstract ordinary build-conformance contract, not source execution."""
from itertools import product
# Names are deliberately abstract observed predicates; no real inputs or gate invocation.
checks = (
    ('locked_image_available', 'build'),
    ('row_well_formed', 'row'),
    ('frozen_source_equal', 'row'),
    ('frozen_offer_equal', 'row'),
    ('approved_image_equal', 'build'),
    ('manifest_purchase_equal', 'build'),
    ('ordinary_build', 'build'),
    ('record_bound', 'build'),
    ('offer_document_valid', 'receiver'),
    ('resolved_comparison_matches', 'verifier'),
    ('subject_consistent', 'build'),
    ('judge_result_defined', 'judge'),
)
def contract(values, cap=False):
    if cap:
        return 'limit'
    for name, part in checks:
        if not values[name]:
            return part
    return 'release'

def main():
    names=[name for name,_ in checks]
    total=0; success=0
    out={}
    for bits in product((False,True),repeat=len(names)):
        v=dict(zip(names,bits))
        expected=all(bits)
        observed=contract(v)
        assert (observed=='release') == expected
        assert contract(v,True)=='limit'
        out[observed]=out.get(observed,0)+1
        total+=1
        success+=expected
    assert total==4096 and success==1
    print('Abstract ordinary equality checks:',len(names))
    print('Boolean valuations:',total,'cap variants:',total,'release:',success)
    print('Result class counts:',sorted(out.items()))
    for name,part in checks:
        v=dict.fromkeys(names,True);v[name]=False
        assert contract(v)==part
    print('Single failed condition controls:',len(names))
    print('Actual gate/compiler/launcher runs: NOT RUN')
if __name__=='__main__':
    main()

# Map the numbered ordinary desk categories to observed contract predicates.
# Only high-level outcomes; the source cross-reference is in MISTAKES.md.
cases = {
    'frozen_source_equal': [1,2], 'row_well_formed':[3,4,5,6],
    'frozen_offer_equal':[7], 'approved_image_equal':[8,10],
    'locked_image_available':[9], 'manifest_purchase_equal':[11,12,13],
    'ordinary_build':[14], 'record_bound':[15,16],
    'offer_document_valid':list(range(17,28)),
    'resolved_comparison_matches':list(range(28,41))+[42,43,44],
    'subject_consistent':[41],
}
def categories():
    by_case={}
    for predicate, ids in cases.items():
        for i in ids:
            assert i not in by_case
            values=dict.fromkeys((name for name,_ in checks),True)
            values[predicate]=False
            by_case[i]=contract(values)
    by_case[45]='nonreturn'
    by_case[46]=by_case[47]='not-established'
    for i in (48,49,50):
        by_case[i]=contract(dict.fromkeys((name for name,_ in checks),True))
    assert sorted(by_case)==list(range(1,51))
    for i in sorted(by_case):
        assert (by_case[i]=='release')==(i in (48,49,50))
        print('desk category',i,by_case[i])
    print('50 categories represented; 45 nonrelease, 3 release, 2 not established.')
if __name__=='__main__':
    categories()
