"""The one frontier run that totals.py did not reach: new SNF program, 1x1, width 285529, grant 10^7."""
from common0373 import *; import certs as c, sys
sys.set_int_max_str_digits(0); a = 1 << 285528; M = lambda v: ((c.z(v),),)
q = run(DRAFT, start(new("snf"), (1, 1, M(a), M(a), M(1), M(1), M(1), M(1), M(a), ()), "a4-pair", 10**7, 10**7), timeout=500); print(q["kind"], q["value"], q["W"], q["at"])
