from generate import stream
import json
for r in stream():
 if r['suite']!='grid':break
 print(json.dumps(r,ensure_ascii=False,separators=(',',':')))
