# Example: consume proposed shape file; no claim of semantic correctness.
import sys,json
from check_shape import check_line,load
schema=json.load(open(sys.argv[1],encoding='utf8'))
with open(sys.argv[2],'rb') as stream:
    for n,raw in enumerate(stream,1):
        ok,why=check_line(schema,raw)
        if not ok:print(n,'shape NO',why);continue
        line=load(raw)
        print(n,line['kind'],list(line),'shape only')
