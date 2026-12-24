"""Shape-only adapter for frozen prior changed-record generators; no start read."""
import pathlib,sys,json
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'delivery'))
from check_shape import check_line,wire
schema=json.load(open(root/'delivery/E4-schema.json'))
def read(start,record,observer):
 for i,l in enumerate(record.splitlines(keepends=True),1):
  ok,msg=check_line(schema,l)
  if not ok:return 'NO',i,msg
 return 'YES',0,'shape only'
