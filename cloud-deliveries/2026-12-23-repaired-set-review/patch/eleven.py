"""The eleven new documents: the program written from the page (1-records/desk.py) against the unchanged decided evaluator."""
import sys,json,subprocess,threading
from pathlib import Path
O=Path(sys.argv[1]); ref=sys.argv[2]; sys.path.insert(0,str(O/"1-records")); import desk
def main():
  for p in sorted((O/"5-faults/new-documents").glob("*.json"))+sorted((O/"1-records/two-gaps").glob("*.json")):
    raw=p.read_bytes().rstrip(b"\n"); d=json.loads(raw)
    for o in ("ordinary","linked-exact"):
      q=subprocess.run([ref,d["batch"]+"/"+d["start"],o,"program-stdin",str(len(raw))],input=raw,capture_output=True)
      a,M=desk.answer(raw,o)
      if q.returncode==0:
        out="".join(desk.render(M)).encode(); print(p.stem,o,"EQUAL, %d bytes"%len(out) if out==q.stdout else "DIFFERENT")
      else: print(p.stem,o,"both refused" if a["ending"]=="refusal" else "DIFFERENT",a.get("count",a.get("reason")),"|",q.stderr.decode().strip()[:70])
threading.stack_size(512*1024*1024); t=threading.Thread(target=main); t.start(); t.join()
