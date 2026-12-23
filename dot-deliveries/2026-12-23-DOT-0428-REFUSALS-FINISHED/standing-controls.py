from standing import classify
P=dict(status='PASS');T=dict(status='TOOL');R=dict(status='RUN')
assert classify(P,dict(status='TOOL',reason='unlisted deliberate control')).startswith('FINDING/')
assert classify(T,R)=='FINDING/stronger-table-refusal'
assert classify(dict(status='PRE',reason='unknown-selection'),dict(status='PRE',report=dict(cause='future-code'))).startswith('FINDING/')
assert classify(dict(status='PRE',reason='unknown-selection'),dict(status='PRE',report=dict(cause='unknown-occurrence')))=='AGREE'
assert classify(P,dict(status='TOOL',reason='program: unbound local d.x at d.r at /program/definitions/d/sites/r/1'))=='LAX/G30-G31-unmodeled-binder-scope'
print('5 controls; unlisted reason, stronger refusal, unknown report alias all findings; named alias and binder omission recognized')
