"""usage: corpus_draw.py DRAW.PY CACHE_DIR  -- outcomes of a draw.py over every record, by message."""
import sys,runpy,collections
from pathlib import Path
m=runpy.run_path(sys.argv[1]); c=collections.Counter(); ex={}
for f in sorted(Path(sys.argv[2]).glob('*.jsonl')):
    try: m['draw'](*m['parse'](f.read_bytes(),'E3'),'hybrid','external-unverified'); k='drawn'
    except Exception as e: k=type(e).__name__+': '+str(e)
    c[k]+=1; ex.setdefault(k,f.name)
for k,n in c.most_common(): print(n,k,ex[k])
