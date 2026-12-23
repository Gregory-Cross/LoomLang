"""The rows of a1_deep.json as programs of a4-pair, with the evaluator's own stream: more open calls than 64."""
import sys,os,json,functools
sys.path.insert(0,os.environ["BOTH"]); import both,a1_bundle
plain=a1_bundle.bundle
for row in json.load(open(both.TREE/"compiler/m2/development/a1_deep.json")):
    if row["frames"]>row["limit"]: continue
    d=json.loads(json.dumps(row["start"])); d["context"]["descriptors"]["profile"]="a4-pair"
    a1_bundle.bundle=functools.partial(plain,depth=row["limit"])
    r=[both.difference(both.evaluated(d,o,60),both.compiled(both.image(d,m),d,o,60)) for o in both.OBSERVERS for m in both.MODES]; print(row["name"],"open calls",row["frames"],"limit",row["limit"],"equal" if not any(r) else r)
