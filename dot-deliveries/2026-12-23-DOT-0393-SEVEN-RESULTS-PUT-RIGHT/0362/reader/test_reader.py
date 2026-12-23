import json
from collections import Counter
from reader import check
cases=json.load(open("cases.json"))
for c in cases:
    result,reason=check(json.dumps(c['input']).encode())
    print(c['name'],result)
    assert result==c['status'],(c['name'],reason)
    if c['causes'] is not None:
        assert Counter(x['cause'] for x in reason)==Counter(c['causes']),(c['name'],reason)
for raw,status in [(b'{"profile":"x","profile":"x"}',"DOCUMENT-ERROR"),(b'\xff',"DOCUMENT-ERROR"),(b'{"context":{}}',"UNSUPPORTED")]:
    assert check(raw)[0]==status
print(f"PASS {len(cases)+3} frozen controls")
