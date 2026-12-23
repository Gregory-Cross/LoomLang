"""Ordinary, non-faulted UBSan lane on the already frozen five largest starts."""
from pathlib import Path as P
from types import SimpleNamespace
import sys,driver
from run_study import gate
from benchgen import SIZES
source,panel,ref,work,inc,lock=[P(x).resolve() for x in sys.argv[1:]]
work.mkdir(exist_ok=True)
bundle,emit=driver.source_modules(source)
a=SimpleNamespace(source=source,panel=panel,reference=ref,work=work,includes=inc,lock=lock,bundle=bundle,emit=emit,buildlog=work/'BUILD.jsonl')
gate(a,[panel/f'{f}-{s[-1]}.json' for f,s in SIZES.items()],'UBSAN-PANEL',['ubsan-combined'])
