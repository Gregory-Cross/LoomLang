from image import *
from three import three
for n, s in three.items():
    got, want = image(s, [], n), evaluator(s)
    ls = [json.loads(l) for l in want["ordinary"][1].splitlines()]
    print(n, "x=5:", ls[-1]["projection"]["result"], ls[-2]["committed_pair"], "events", len(ls)-1, "bytes", len(want["ordinary"][1]), "image equal under both observers:", got == want)
