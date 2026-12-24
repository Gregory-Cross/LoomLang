"""Post-freeze, targeted falsification of independent necessity screen."""
import sys
from experiment import draw,check,h
x=draw(0)
x['program']={'entry':'d','definitions':{'d':{'parameters':['p'],'root':'s','sites':{'s':['literal','full destination']}}}}
x['pool']['full destination']=14
x['selection']=['d','s',1]
ans,pair=check(x)
print(ans)
if pair:print('digests',h(pair[0]),h(pair[1]))
# literal label is allowed by EDITION.md §E3-a (pool label any PI15 string);
# the first screen must not confuse a label with diagnostic string.
