"""Independent mark arithmetic from exact JSONL source; not importing renderer."""
import json, pathlib, sys, xml.etree.ElementTree as ET
q=pathlib.Path(sys.argv[1]); d=q/'delivery'; ns={'s':'http://www.w3.org/2000/svg'}
for f in sorted((d/'pictures').glob('*.svg')):
    stem=f.stem.removesuffix('-ledger').removesuffix('-timeline')
    r=[json.loads(x) for x in next((q/'inputs').rglob(stem+'.jsonl')).read_text().splitlines()]
    a=ET.parse(f); txt='\n'.join(e.text or '' for e in a.findall('.//s:text',ns)); end=r[-1]['projection']
    initial=r[0]['initial']; balances=initial[:]
    for x in r[:-1]:
        assert x['balances_before']==balances
        balances=[balances[i]-x['event_debit'][i] for i in range(2)]
        assert balances==x['settled']
    assert f'initial W/C {initial} • final settled W/C {balances}' in txt
    assert ('formed value ID 1' in txt)==('result' in end)
    assert ('END stop:' in txt)==('stop' in end)
    assert ('Selected sample' in txt)==(r[0]['observer']=='linked-exact')
    if 'available' in end:
        assert json.dumps(end['available'],separators=(',',':')) in txt
    print(f.name,'balance/result/formation/sample textual summary verified')
for f in sorted((d/'comparison').glob('*hybrid.svg')):
    n=5 if 'small' in f.name else 10000
    txt='\n'.join(e.text or '' for e in ET.parse(f).findall('.//s:text',ns))
    import re
    lines=[(int(a),int(b)) for a,b in re.findall(r'L(\d+)–(\d+) W/C',txt)]
    assert lines[0][0]==1 and lines[-1][1]==n+1
    assert all(a==b+1 for (_,b),(a,_) in zip(lines,lines[1:]))
    assert len(lines)<=40
    print(f.name,len(lines),'contiguous bins total',n+1)
