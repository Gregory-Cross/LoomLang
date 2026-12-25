"""A start that pays little and writes much: step i makes a pair of the pair before, twice, and the record spells every value out.
python3 big.py docs/start/first.json N > big.json"""
import json, sys
src, n, sites = json.load(open(sys.argv[1])), int(sys.argv[2]), {}
for i in range(1, n + 1):
    for s in "ab": sites[f"{s}{i}"] = ["local", "main.x"] if i == 1 else ["local", f"main.l{i-1}"]
    sites[f"m{i}"], sites[f"l{i}"] = ["tuple", [f"a{i}", f"b{i}"]], ["let", f"m{i}", f"l{i+1}" if i < n else "end"]
sites["end"] = ["local", f"main.l{n}"]
src["program"] = {"entry": "main", "definitions": {"main": {"parameters": ["x"], "root": "l1", "sites": sites}}}
src["grant"], src["selection"] = {"W": 10**6, "C": 10**6}, ["main", "m1", 1]
print(json.dumps(src))
