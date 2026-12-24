"""Turn a supplied shelf input into exact resolved E4 stdin bytes."""
import json,sys
from pathlib import Path
from produce import make_start,raw
p=Path(__file__).parent
x=json.loads(Path(sys.argv[1]).read_text())
t=json.loads((p/'program.json').read_text())
sys.stdout.buffer.write(raw(make_start(x,t)))
