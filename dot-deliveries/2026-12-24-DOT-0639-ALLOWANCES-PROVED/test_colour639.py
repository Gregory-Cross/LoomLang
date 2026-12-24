import json,pathlib,copy
from allowance_colour639 import grant_if_evidence
for c in json.load(open(pathlib.Path(__file__).with_name('COMMAND-CASES.json'))):
    x=c['data'];r=grant_if_evidence(x);assert r==tuple(c['grant'])
    print(c['n'],r)
tests=[
 ('wrong-shape',[3,3,[6,5,3],[0,1],[0,1,2]]),
 ('too-wide',[3,3,[14,5,3],[0,1,2],[0,1,2]]),
 ('diagonal',[3,3,[7,5,3],[0,1,2],[0,1,2]]),
 ('asymmetry',[3,3,[2,5,3],[0,1,2],[0,1,2]]),
 ('improper',[3,3,[6,5,3],[0,0,2],[0,1,2]]),
 ('range',[3,3,[6,5,3],[0,1,3],[0,1,2]]),
 ('duplicate',[3,3,[6,5,3],[0,1,2],[0,0,2]]),
 ('wrong-kind',[3,3,[6,5,3],[0,1,2],[0,1,True]]),
 ('unjoined',[3,2,[2,1,0],[0,1,0],[0,2]])]
for tag,x in tests:
    assert grant_if_evidence(x) is None,tag
    print(tag,'no proved number')
