"""Read only completed hash-bound images from this card's own scratch.
Skip any target key already present; no rebuild or change to image bytes."""
from pathlib import Path
import shutil,json,hashlib,sys
src,dst=map(Path,sys.argv[1:])
n=0
for fold in sorted(src.iterdir()):
    if len(fold.name)!=64 or (dst/fold.name).exists():continue
    imgs=fold/'image'
    for binding in imgs.glob('*.json'):
        m=json.loads(binding.read_bytes())
        exe=imgs/(binding.stem+'.exe')
        if not exe.exists() or hashlib.sha256(exe.read_bytes()).hexdigest()!=m['program']:continue
        target=dst/fold.name
        try:target.mkdir()
        except FileExistsError:break
        shutil.copytree(imgs,target/'image')
        assert hashlib.sha256((target/'image'/exe.name).read_bytes()).hexdigest()==m['program']
        n+=1;break
print(n,'completed exact images copied')
