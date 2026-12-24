"""My own cases for the two lines of run_sheet.py: words on standard error with exit 2 -> the sheet's word; and the check of the folder above."""
import sys,os,pathlib,tempfile
S=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(S/'b0/docs/start')); sys.dont_write_bytecode=True
import run_sheet as r
def word(err,code=2,out=b''): 
    raw=b'{}'; s={'exit':code,'stopped':None,'taken':2,'start':{'bytes':2}}
    return r.verdict(s,{'start':raw,'record':out,'stderr':err})[0]
for w,want in ((b'SIGQUIT: quit\nPC=0x1 m=0\n','unfinished'),(b'SIGABRT: abort\n','unfinished'),(b'SIGSEGV: segmentation violation\n','unfinished'),(b'warning\nSIGQUIT: quit\n','unfinished'),
 (b'program: a SIGQUIT: b\n','refused'),(b'program: unknown member SIGX at /SIGX\n','refused'),(b'refused: SIG\n','refused'),(b'SIGNATURE is wrong\n','refused'),(b'SIG: x\n','refused'),(b'sigquit: x\n','refused'),(b'\r\nSIGQUIT: quit\r\n','unfinished'),
 (b'disk is full\n','refused (edition 4: incomplete)'),(b'out of memory\n','refused (edition 4: incomplete)')):
    print(word(w).ljust(11),want.ljust(34),w)
with tempfile.TemporaryDirectory() as t:
    os.chdir(t); start=str(S/'b0/docs/start/first.json'); ev=str(S/'loom3/evaluator')
    os.mkdir('up'); open('file','w').close(); os.symlink('nowhere','dead'); os.symlink('up','link')
    for f in ('a','up/a','link/b','./c','up/../d','none/a','file/a','dead/a','dead','up/','.'):
        try: print(f.ljust(8), r.run(start,f,ev)[0]['ended'])
        except (OSError,ValueError) as w: print(f.ljust(8),'No:',w)
    os.chmod('up',0)
