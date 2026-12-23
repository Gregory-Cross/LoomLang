"""Extract the exact result and committed pair of a complete native stream."""
import json, sys
last=None
pv=None
with open(sys.argv[1],'rb') as f:
    for b in f:
        assert b.endswith(b'\n')
        if b'"kind":"private-event"' in b:pv=json.loads(b)
        last=json.loads(b)
assert last['kind']=='public-projection'
result=last['projection']['result']
assert type(result) is int
print('result',result,'paid events',pv['committed_prefix_after'],'paid pair',pv['committed_pair'])
