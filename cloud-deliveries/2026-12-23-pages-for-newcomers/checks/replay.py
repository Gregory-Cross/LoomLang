#!/usr/bin/env python3
"""Run the commands of docs/start/RUN.md as they stand, on an empty Ubuntu, and compare with what the pages promise."""
import re,subprocess,sys,pathlib
PAGES=pathlib.Path(sys.argv[1]); run=(PAGES/"RUN.md").read_text()
blocks=re.findall(r"```sh\n(.*?)```",run,re.S); rec=re.findall(r"```sh\n(.*?)```",(PAGES/"RECORD.md").read_text(),re.S)
script="set -e\ncd ~\n"+"\n".join(b.replace("apt-get install","apt-get install -y") for b in blocks[:2])+"cp ../loom-linux/record.jsonl ../first.jsonl\n"+blocks[2]+"cp ../first.jsonl ../loom-linux/record.jsonl\n"+rec[0]
print("$",script.replace("\n","\n$ "))
p=subprocess.run(["bash","-c",script],capture_output=True,text=True); out=p.stdout; print(out[-3500:],p.stderr[-800:],"exit",p.returncode)
want=[re.findall(r"```text\n(.*?)```",run,re.S)[0],re.findall(r"```text\n(.*?)```",(PAGES/"RECORD.md").read_text(),re.S)[0]]
ok=p.returncode==0 and all(w in out for w in want) and len(re.findall(r" PASS$",out,re.M))==13 and sum(int(x) for x in re.findall(r"^\S+ (\d+) \d+ [0-9a-f]{64} ",out,re.M))==904
print("PAGE HOLDS" if ok else "PAGE FAILS"); sys.exit(not ok)
