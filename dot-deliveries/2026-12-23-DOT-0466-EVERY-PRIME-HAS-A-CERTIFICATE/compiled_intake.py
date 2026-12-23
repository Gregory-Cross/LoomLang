"""Try the bound base compiler on exact large starts; never substitute unbound peer patches."""
import pathlib,sys,hashlib,json,resource
q=pathlib.Path(__file__).resolve().parent.parent
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
# Import only the staged exact base compiler directory.
sys.path.insert(0,str(q/'source/compiler/m2/machine'))
import a1_emit as E
for name in ('large-50','large-100','large-200'):
    raw=(q/'starts'/(name+'.json')).read_bytes()
    r=dict(name=name,document_sha256=hashlib.sha256(raw).hexdigest())
    try:
        E.emit(raw,'production')
        r['status']='emit returned (NOT built)'
    except Exception as e:
        r.update(status='emit refused',type=type(e).__name__,detail=str(e).replace(str(q),'.'))
    print(json.dumps(r,separators=(',',':')))
