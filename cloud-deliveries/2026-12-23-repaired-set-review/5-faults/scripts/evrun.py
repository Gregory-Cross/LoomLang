import subprocess
def run(ref,data,obs):
    p=subprocess.run([ref,__import__('json').loads(data)["batch"]+"/"+__import__('json').loads(data)["start"],obs,"program-stdin",str(len(data))],input=data,capture_output=True,timeout=60)
    return p.returncode,p.stdout,p.stderr
