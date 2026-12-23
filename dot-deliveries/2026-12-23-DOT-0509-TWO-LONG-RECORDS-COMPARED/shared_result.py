from harness import *
r=json.loads(lines[-1]);r['projection']['result']=999999
same=b''.join(lines[:-1]+[encode(r)])
print(json.dumps(dict(shared_wrong_projection=one(same,same),note='well-shaped result changed; byte comparison does not establish correct computation')))
