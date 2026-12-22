from starts_generator import Build, lit, analysis, local
from pathlib import Path
import json
# E3-c 67 acquisition before release; outside-choice subject itself none.
v=Build().make("H29",analysis(lit("nn"),"b",local("b")),"a3b-pair",
    {"x":1,"e":["tuple",[]],"nn":["case","option",2,0,"e"]},
    "Outside choice returns the very same admitted none as subject")
Path("starts/H29.json").write_text(json.dumps(v["doc"],separators=(",",":"))+"\n",encoding="utf8")
Path("STARTS-SUPPLEMENT.json").write_text(json.dumps([{"id":v["id"],"description":v["description"]}],indent=2)+"\n",encoding="utf8")
