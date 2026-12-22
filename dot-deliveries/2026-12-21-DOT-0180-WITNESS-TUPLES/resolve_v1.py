"""Recreate the distinct post-reveal evaluator without changing v0."""
from pathlib import Path

p=Path(__file__).parent
src=(p/'evaluator_v0.py').read_text(encoding='utf-8')
changes=(
    ("TOP = '[entry]'","TOP = 'entry'"),
    ("            op = t[0]\n            ch = children(t)",
     "            op = t[0]\n            if profile not in PROFILES and op in (*A2B,'case'):\n                raise Invalid('unknown profile disables non-core syntax')\n            ch = children(t)"),
    ("        self.number = self.act = self.paid = 0",
     "        self.number = self.paid = 0\n        self.act = 1"),
    ("                phases.extend(['WorkHold','SizePass','ConstructionCheck'])",
     "                phases.extend(['WorkHold','SizePass'])"),
    ("                if widths is not None:\n                    phases.append('Release')",
     "                if widths is not None:\n                    phases.extend(['ConstructionCheck','Release'])"),
    ("        row.update(result=v.name, debit=(w,c), post=(self.w,self.c), **disclosure)",
     "        row.update(result=v.name, debit=(w,c), post=(self.w,self.c), **disclosure)\n        if op=='tuple' and kind(v.content)=='tuple':\n            row['slots']=tuple(self.canon[x] for x in v.content)\n        if op in ('length','add','sub') and natural(v.content):\n            row['computed_natural']=v.content"),
    ("            self.act += 1\n            result = self.run_site",
     "            self.rows[-1]['bound_positions']=tuple(v.name for v in binder.values())\n            self.act += 1\n            result = self.run_site"),
    ("    def form(self, content):\n        if content in self.canon:",
     "    def form(self, content):\n        self.check_formed_shape(content)\n        if content in self.canon:"),
    ("    def form(self, content):",
     "    def check_formed_shape(self, content):\n        memo={}\n        def size(v):\n            if natural(v) or v==NONE:\n                return 1\n            k=id(v)\n            if k not in memo:\n                n=1\n                for x in v:\n                    n+=size(x)\n                    if n>LIMIT:\n                        raise ModelCap('expanded staged form before host content hashing')\n                memo[k]=n\n            return memo[k]\n        size(content)\n\n    def form(self, content):"),
)
for old,new in changes:
    assert src.count(old)==1
    src=src.replace(old,new)
out=p/'evaluator_v1.py'
if out.exists() and out.read_bytes()!=src.encode('utf-8'):
    import sys
    assert sys.argv[1:]==['--replace-post-reveal'], 'post-reveal source drift'
if not out.exists() or out.read_bytes()!=src.encode('utf-8'):
    out.write_text(src,encoding='utf-8',newline='\n')
