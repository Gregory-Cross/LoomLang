"""Run exact peer Linux wrapper, serialize its test executor (no assertion or fixture changes)."""
import concurrent.futures,runpy,sys,pathlib
class Serial(concurrent.futures.ThreadPoolExecutor):
 def __init__(self,max_workers=None,*a,**kw): super().__init__(1,*a,**kw)
concurrent.futures.ThreadPoolExecutor=Serial
q=pathlib.Path(__file__).resolve().parent.parent
wrapper=q/'tools/on_linux.py'
sys.path.insert(0,str(wrapper.parent))
sys.argv=[str(wrapper),str(q/'source/compiler/m2/development/a4_compared.py'),str(q/'kept-work'),*sys.argv[1:]]
runpy.run_path(str(wrapper),run_name='__main__')
