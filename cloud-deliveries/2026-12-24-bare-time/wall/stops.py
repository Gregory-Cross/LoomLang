"""Does the program by hand stop where the compiled one stops? The graph on 42 points with 60 allowances. argv: build"""
import json, pathlib, random, subprocess, sys, re; sys.path.insert(0, str(pathlib.Path(__file__).parent.parent/"tools")); import run as R
random.seed(20); d = json.loads((R.S/"long/20-42.json").read_bytes()); given = open(R.S/"t/20-42.txt", "rb").read(); same = 0; kinds = {}
for k in range(60):
    W, C = (random.randrange(1, 23089700), 10**7) if k % 3 == 0 else (10**8, random.randrange(1, 2194200)) if k % 3 == 1 else (random.randrange(1, 60000), random.randrange(1, 6000))
    d["grant"] = {"W": W, "C": C}; offer = R.a1_emit.prepare(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), "ordinary")[1]
    said = R.run([str(R.S/"exe"/sys.argv[1]/"20-42/program")], offer)[3].decode()
    a = re.search(r"ending (\w+)", said)[1], re.search(r"paid (.*)", said)[1]
    h = subprocess.run([str(R.S/"t/graph1-O2"), str(W), str(C), "1"], input=given, capture_output=True).stdout.decode()
    b = "result" if "stopped" not in h else re.search(r"stopped: (\w+)", h)[1], " ".join(re.search(r"paid (\d+) (\d+) for (\d+)", h).groups())
    same += a == b; kinds[a[0]] = kinds.get(a[0], 0) + 1
    if a != b: print("DIFFERENT", W, C, a, b)
print(same, "of 60 the same", kinds)
