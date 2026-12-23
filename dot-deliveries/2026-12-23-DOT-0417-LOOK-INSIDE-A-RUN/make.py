from pathlib import Path
import json
p=Path(__file__).parent
a=[]
for key,name in [('add','Add 1 and 2'),('compare','Compare 1 and 2'),('shared-4','Shared tuple'),('grant-2','Work runs out'),('calls-4','Calls across definitions')]:
 a.append(dict(name=name,program=(p/'examples'/f'{key}.json').read_text(),record=(p/'examples'/f'{key}-linked-exact.jsonl').read_text()))
template=(p/'template.html').read_text()
# JSON string literal data inside script element must not contain closing script markup.
data=json.dumps(a,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
(p/'viewer.html').write_text(template.replace('@@DATA@@',data).replace('@@PARSER@@',(p/'parser.js').read_text()).replace('@@UI@@',(p/'ui.js').read_text()))
