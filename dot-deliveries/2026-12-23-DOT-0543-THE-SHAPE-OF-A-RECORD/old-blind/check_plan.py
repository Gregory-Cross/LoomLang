import attack, json, collections
p=[json.loads(l) for l in attack.PLAN.read_text().splitlines()]
by=collections.defaultdict(list)
for x in p:by[x['name'],x['observer']].append(x)
bad=[];allsha=set();n=0
for name,ob,r in attack.records():
 if (name,ob) not in by:continue
 lines=[json.loads(l) for l in r.split(b'\n') if l]
 if attack.dump(lines)!=r:bad.append((name,ob,'serialization'))
 for x in by[name,ob]:
  b=attack.mutate(r,x['recipe']);assert b!=r and attack.sha(b)==x['mutated_sha256'] and attack.sha(r)==x['original_sha256']
  allsha.add(x['mutated_sha256']);n+=1
print('records checked',n,'unique mutant digests',len(allsha),'source serialization mismatches',len(bad))
if bad:print('mismatch count only; re-freeze necessary')
assert n==500 and len(allsha)==500 and not bad
