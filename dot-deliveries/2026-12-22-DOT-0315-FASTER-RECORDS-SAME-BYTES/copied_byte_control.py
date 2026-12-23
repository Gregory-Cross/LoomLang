"""Only the scratch capture copy changes, not a native image or runtime."""
from pathlib import Path
import sys,json,hashlib
from driver import files_equal
src,out=map(Path,sys.argv[1:])
b=src.read_bytes()
assert b and b[0]==ord('{')
out.write_bytes(b)
same=files_equal(src,out)
# Change a single ASCII byte of copied text, with byte count unchanged.
i=b.index(b'"')
mut=b[:i]+b'!'+b[i+1:]
out.write_bytes(mut)
different=not files_equal(src,out)
print(json.dumps(dict(same_copy_accepted=same,altered_copy_refused=different,source_sha256=hashlib.sha256(b).hexdigest(),copied_sha256=hashlib.sha256(mut).hexdigest(),offset=i,bytes=len(mut),length_unchanged=len(b)==len(mut))))
assert same and different
