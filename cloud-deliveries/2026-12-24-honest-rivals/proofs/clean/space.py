import re,sys
from pathlib import Path
d=Path(sys.argv[1])
for m in 'Zeros Rearranged Columns Search Steps Input Run Sound Answered Program'.split():
    f=d/(m+'.lean');out=[]
    for l in f.read_text().split('\n'):
        k=re.match(r' *',l).end();h,b=l[:k],l[k:]
        parts=re.split(r'("[^"]*"|`[^`(]*`)',b)
        for i in range(0,len(parts),2):
            p=parts[i]
            if b.startswith(('/-','--')) :continue
            p=re.sub(r',(?=\S)',', ',p)
            p=re.sub(r'(?<![:<>≤=!])=(?![>=])',' = ',p)
            p=re.sub(r'(≤|≠|∈)',r' \1 ',p)
            p=re.sub(r'(?<![<|&^])<(?![<;|])',' < ',p)
            p=re.sub(r'(?<=\w):(?=[\w∀∃(\[¬])(?<!`)',' : ',p)
            p=re.sub(r'(?<=[)}\]]):(?=[\w∀∃(\[¬])',' : ',p)
            p=re.sub(r';(?=[^\s>])','; ',p)
            p=re.sub(r'(∣∣∣|\|\|\||&&&|\^\^\^|<<<|>>>)',r' \1 ',p)
            p=re.sub(r'(?<=\S) {2,}(?=\S)',' ',p)
            p=re.sub(r' +([),\]⟩])',r'\1',p)
            parts[i]=p
        b=''.join(parts);b=re.sub(r'(?<=\S) {2,}(?=\S)',' ',b)
        b=b.replace('< ;>','<;>').replace('(∀ ','(∀ ')
        out.append((h+b.strip()).rstrip())
    f.write_text('\n'.join(out))
