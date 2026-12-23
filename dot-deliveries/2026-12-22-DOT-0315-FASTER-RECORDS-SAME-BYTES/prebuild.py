"""Only compile frozen bench and exact E3 normal arms, same cache."""
import sys
from pathlib import Path as P
from types import SimpleNamespace
import driver
from run_study import image
from benchgen import SIZES
source,panel,includes,work,lock=[P(x).resolve() for x in sys.argv[1:]]
work.mkdir(exist_ok=True)
bundle,emit=driver.source_modules(source)
a=SimpleNamespace(source=source,includes=includes,work=work,lock=lock,bundle=bundle,emit=emit,buildlog=work/'BUILD.jsonl')
for f,s in SIZES.items():
    doc=panel/f'{f}-{s[-1]}.json'
    for arm in ('baseline','clean','literal','balance','combined'):
        try: image(doc,arm,a);print(doc.stem,arm,'built',flush=True)
        except Exception as e:print(doc.stem,arm,'NOT BUILT',str(e)[-1000:],flush=True)
