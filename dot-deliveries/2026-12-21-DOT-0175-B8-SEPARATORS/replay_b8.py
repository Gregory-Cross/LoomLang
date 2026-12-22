#!/usr/bin/env python3
"""Mechanical replay launcher: provide a stdlib binding, and canonicalize the
certificate object's key order (the frozen scorer assembles one map from a set).
Neither operation changes a rule, comparison, or certificate value.
"""
from pathlib import Path
import itertools,json,sys
import score_b8
score_b8.itertools=itertools
score_b8.main(Path(sys.argv[1]))
p=Path(__file__).resolve().parent/'MINIMAL.json'
obj=json.loads(p.read_bytes())
p.write_text(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
