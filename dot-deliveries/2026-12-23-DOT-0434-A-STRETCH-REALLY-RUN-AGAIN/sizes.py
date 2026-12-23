from trial import *
for i in range(10):
 d=large(i);ob='linked-exact' if i%2 else 'ordinary';states,chunks=boundaries(d,ob);offset=0
 for j,s in enumerate(states):
  print(json.dumps(dict(start=d['start'],observer=ob,transition=j,state_bytes=len(s),state_sha=sha(s),prefix_bytes=offset)))
  if j<len(chunks):offset+=len(chunks[j])
