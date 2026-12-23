"""PROPOSED: the smallest extension of 0299's maker, as five exact text replacements in a copy of maker.py.

usage: python3 -B extend.py MAKER_FOLDER NEW_FOLDER     then generate.py NEW_FOLDER OUT.jsonl 3000"""
import pathlib, shutil, sys
EDITS = [("x=eligible[-1]; w,c", "x=R.choice(eligible); w,c"),                                   # cut or stop at any event, not only at the last
 ("    if eligible:\n", "    R=random.Random('extend %d'%seed)\n    if events:s=R.choice(events);d['selection']=s['site']+[s['visit']]\n    if eligible:\n"),   # sample any event
 ("N=lambda:self.r.randrange(1,12)", "N=lambda:self.r.choice([self.r.randrange(1,12)]+[(1<<w)-self.r.randrange(2) for w in (31,32,33,63,64,65)])"),   # word boundaries
 ("x,y=self.r.choice([(4,5),(5,4),(4,4)])", "w=self.r.choice([2,31,32,33,64,65,70]);q=1<<self.r.randrange(w);x=1<<w;x,y=self.r.choice([(x,x+q),(x+q,x),(x,x)])"),   # first difference at any digit
 ("            return S(['call',g,[C(0,L(6))]])", "            if self.r.randrange(2):\n                self.defs[g]['sites'].update({p:['local',g+'.r1.x'],b:['local',g+'.r0.x']});self.defs[g]['rules'].reverse()\n            return S(['call',g,[C(0,L(6))]])")]   # a self call that lands on an earlier rule
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); shutil.copytree(src, out); t = (out / "maker.py").read_text()
for old, new in EDITS: assert t.count(old) == 1, old; t = t.replace(old, new)
(out / "maker.py").write_text(t); print(len(EDITS), "replacements")
