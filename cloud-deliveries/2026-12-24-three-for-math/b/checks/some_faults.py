"""The planted faults whose title has one of the given words, without the check of the whole folder first (run that apart). some_faults.py PATH/E4-shelf WORD..."""
import importlib.util,sys
from pathlib import Path
home=Path(sys.argv[1]).resolve()
spec=importlib.util.spec_from_file_location("check",home/"checks/check.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.FAULTS=[f for f in m.FAULTS if any(w in f[0] for w in sys.argv[2:])]
whole=m.check
m.check=lambda place,*a:0 if place==home else whole(place,*a)
m.HERE=home
sys.exit(m.faults())
