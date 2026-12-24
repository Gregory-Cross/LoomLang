"""fill_freeze.py REPOSITORY COMMIT IMAGES DRAFT OUT RECORD ... : fills the gaps of the draft and writes OUT, which must not exist. It writes the file itself, since `>` of
Windows PowerShell 5.1 would change the bytes. Every value is computed. Exit 1 and nothing written if one is missing."""
import datetime, hashlib, json, re, subprocess, sys
from pathlib import Path
repo, commit, images, draft, records = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[6:]
sha = lambda b: hashlib.sha256(b).hexdigest()
def git(*a, data=None): return subprocess.run(["git", "-C", repo, *a], input=data, capture_output=True, check=True).stdout
commit = git("rev-parse", "--verify", commit + "^{commit}").decode().strip(); blob = lambda p: git("cat-file", "blob", "%s:%s" % (commit, p)); name = lambda p: git("rev-parse", "%s:%s" % (commit, p)).decode().strip()
def folder(p):
    files = sorted(git("-c", "core.quotepath=off", "ls-tree", "-r", "--name-only", "-z", commit + ":" + p).decode().split("\0")[:-1])
    return sha("".join("%s  %s\n" % (sha(blob(p + "/" + f)), f) for f in files).encode())
E4 = "compiler/m2/editions/E4/"; v = {"COMMIT": commit, "TIME": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")}
for key, p in (("PAGE", E4 + "EDITION.md"), ("MEMBERS", E4 + "MEMBERS.md"), ("DIVISION", E4 + "DIVISION-PRICE.md"), ("DESCRIPTOR", E4 + "descriptor.json"), ("CHECKS", E4 + "checks.json"), ("RUN", "reference/ocaml/run.py")): v[key + "_SHA"], v[key + "_GIT"] = sha(blob(p)), name(p)
for key, p in (("TESTS", E4 + "tests"), ("SOURCES", "reference/ocaml/src")): v[key + "_SHA"], v[key + "_GIT"] = folder(p), name(p)
run = blob("reference/ocaml/run.py").decode()
for key in ("regular", "probe"):
    b = (images / key / "evaluator.exe").read_bytes(); v[key.upper() + "_SHA"], v[key.upper() + "_GIT"] = sha(b), git("hash-object", "--stdin", data=b).decode().strip()
    if sha(b) not in run: sys.exit("run.py of the commit doesn't name the %s image" % key)
page = blob(E4 + "EDITION.md").decode()
for p in ("MEMBERS.md", "DIVISION-PRICE.md", "descriptor.json"):
    if sha(blob(E4 + p)) not in page: sys.exit("the page names another digest for " + p)
if "PROPOSED" in page or json.loads(blob(E4 + "checks.json"))["descriptor_sha256"] != v["DESCRIPTOR_SHA"]: sys.exit("the page isn't decided, or checks.json names another descriptor")
v["DOCUMENTS"] = str(blob(E4 + "tests/starts.jsonl").count(b"\n"))
v["SMALL"] = str(sum(l.split("\t")[1] == "small" for l in blob(E4 + "tests/SET.tsv").decode().split("\n")[1:-1]))
if not records: sys.exit("no record of the owner's answer")
v["RECORDS"] = ", ".join("`%s` (SHA-256 `%s`)" % (Path(r).name, sha(Path(r).read_bytes())) for r in records)
t = draft.read_text(encoding="utf-8"); t = re.sub(r"\*\*PROPOSED · Draft\..*?\n\n", "", t, flags=re.S); t = t[:t.index("\n## The day of the freeze")]
code = lambda m: v[m[1]] if m[1] in ("TIME", "RECORDS", "DOCUMENTS", "SMALL") or m.string[m.start() - 1] in "` " and "`" in m.string[m.string.rfind("\n", 0, m.start()) + 1:m.start()].split("| ")[-1] else "`%s`" % v[m[1]]
t = re.sub(r"<<([A-Z_]+)>>", code, t)
if "<<" in t or "PROPOSED" in t or "whoever fills this page" in t.lower(): sys.exit("a gap is open")

with open(sys.argv[5], "xb") as f: f.write(t.encode("utf-8"))
print("written:", sys.argv[5])
