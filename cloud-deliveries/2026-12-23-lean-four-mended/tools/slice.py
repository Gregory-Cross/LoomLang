#!/usr/bin/env python3
"""The faults.py of a folder, every N-th fault from the I-th on, one Lean at a time: slice.py FAULTS.PY I N [WORD...]"""
import importlib.util, os, sys
file, i, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
os.cpu_count = lambda: 1
spec = importlib.util.spec_from_file_location("faults", file)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.FAULTS = m.FAULTS[i::n]
sys.argv = [file, *sys.argv[4:]]
if not sys.argv[1:] and i: sys.argv += sorted({f[0] for f in m.FAULTS})          # the control once is enough
sys.exit(m.main())
