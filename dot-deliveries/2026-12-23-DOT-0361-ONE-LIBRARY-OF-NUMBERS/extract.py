"""Copy deterministic transitive closure. Entry is selected explicitly."""
import json,sys,pathlib
from integrate import extract,encode
if __name__=='__main__':
 p=pathlib.Path(sys.argv[1]);entry=sys.argv[2];out=pathlib.Path(sys.argv[3]);wanted=sys.argv[4:] or [entry]
 x=extract(json.loads(p.read_text()),wanted,entry)
 with out.open('xb') as f:f.write(encode(x))
