"""Verify copied public input bytes against the sealed public list.
Run in q0210 scratch before sealing delivery. No external files opened.
"""
import json
from pathlib import Path
import hashlib

root=Path(__file__).resolve().parent.parent
m=json.loads((root/'public-inputs.json').read_bytes())
files=m['files']
assert len(files)==26 and len({f['path'] for f in files})==26
for f in files:
    actual=hashlib.sha256((root/'inputs'/f['path']).read_bytes()).hexdigest()
    assert actual==f['sha256'],f['path']
    print(f['path'],actual)
print('26/26 public blobs match')
