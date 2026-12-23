"""Peak resident memory of the evaluator, each run in its own Python child so that the maximum belongs to it."""
import sys
from lib import *
import more
if len(sys.argv) > 1:
    f, n = sys.argv[1], int(sys.argv[2])
    r = run(more.FAMILIES[f][0](n)[0])
    print(f, n, '| W C', *r['paid'], '| output', r['out'], '| peak KiB', resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
else:
    for f, ns in (('pooldag', (0, 11, 12, 13, 14, 15)), ('fixeddag', (8, 10, 12, 14)), ('plainloop', (50, 200, 800)), ('hidden', (4, 64))):
        for n in ns:
            subprocess.run([sys.executable, __file__, f, str(n)], check=True)
