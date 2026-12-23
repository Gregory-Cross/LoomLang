import json, pathlib
from copy import deepcopy
p=pathlib.Path('q0388/inputs/cloud-deliveries/2026-12-23-pages-for-newcomers/pages/docs/start/first.json')
base=json.loads(p.read_text()); out=pathlib.Path('q0388-reader')
cases=[]
def case(name,grant,sel,expected,obs=('ordinary','linked-exact')):
    s=deepcopy(base); s['batch']='mine'; s['start']=name
    if grant is not None:s['grant']=grant
    if sel is not None:s['selection']=sel
    cases.append(dict(start=name,observers=list(obs),expected=expected));(out/(name+'.json')).write_text(json.dumps(s)+'\n')
for name, w,c,expected in [
('exact',36,3,'return 7; pay 36,3; selected debit 33,3; selected available 0,0'),
('greater',37,4,'return 7; pay 36,3; selected debit 33,3; selected available 1,1'),
('lessW',35,3,'work stop on sum; pay 3,0; selected debit 0,0; selected available 32,3'),
('lessC',36,2,'construction stop on sum; pay 3,0; selected debit 0,0; selected available 33,2'),
('lessBoth',35,2,'work stop on sum; pay 3,0; selected debit 0,0; selected available 32,2'),
('entry0',0,3,'work stop on entry; pay 0,0; selected debit 0,0; selected available 0,3'),
]:case(name,{'W':w,'C':c},None,expected)
case('unused',{'W':36,'C':3},['main','sum',2],'return 7; selected debit 0,0; selected available 0,0')
case('zeroVisit',{'W':36,'C':3},['main','sum',0],'ordinary return 7; linked pre-entry one ground, exit 0, no payment')
case('unknownSite',{'W':36,'C':3},['main','not_a_site',1],'ordinary return 7; linked pre-entry one ground, exit 0, no payment')
case('twoFaults',{'W':36,'C':3},['main','not_a_site',0],'ordinary return 7; linked pre-entry two grounds, exit 2, no canonical record')
case('missingC',{'W':36},None,'both observers pre-entry one ground, exit 0, no payment')
case('malformed',{'W':36,'C':3},None,'both observers exit 2, diagnostic stderr, no record')
(out/'malformed.json').write_text('{"batch":"mine", "start":"malformed",\n')
(out/'predictions.json').write_text(json.dumps(cases,indent=2)+'\n')
