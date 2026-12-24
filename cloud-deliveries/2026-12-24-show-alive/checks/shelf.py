"""Every program of the shelf under each answer to the open choices. usage: python3 shelf.py TOOL SHELFRECORDS [START RECORD]...   Four at once"""
import concurrent.futures as cf, glob, json, os, subprocess, sys
T, R = sys.argv[1:3]
O = {"draft": [], "last go": ["--last-call", "go"], "go, not 1st": ["--last-call", "go-not-first"], "never read": ["--unread", "never"], "no more read": ["--unread", "drop"], "names free": ["--waiting", "free"], "go + drop": ["--last-call", "go", "--unread", "drop"]}
runs = [(os.path.basename(f)[:-11], f, f.replace(".start.json", ".stdout.jsonl")) for f in glob.glob(R + "/*.start.json")]
runs.sort(); runs += [(os.path.basename(a)[:-5], a, b) for a, b in zip(sys.argv[3::2], sys.argv[4::2])]
def one(j): return json.loads(subprocess.run([sys.executable, T, j[0][1], j[0][2], "--json", *O[j[1]]], capture_output=True, text=True, check=True).stdout)
jobs = [(r, o) for r in runs for o in O]; jobs.sort(key=lambda j: -os.path.getsize(j[0][2]))
with cf.ThreadPoolExecutor(4) as ex: got = dict(zip([(j[0][0], j[1]) for j in jobs], ex.map(one, jobs)))
print(f"{'program':<36}{'steps':>6} |{'values':>7}{'calls':>6}{'names':>6}{'asks':>5} |" + "".join(f"{o:>13}" for o in O))
for r in runs:
    g = got[r[0], "draft"]; print(f"{r[0]:<36}{g['steps']:>6} |{g['values']:>7}{g['calls']:>6}{g['waiting']:>6}{g['asked']:>5} |" + "".join(f"{got[r[0], o]['peak']:>13}" for o in O))
