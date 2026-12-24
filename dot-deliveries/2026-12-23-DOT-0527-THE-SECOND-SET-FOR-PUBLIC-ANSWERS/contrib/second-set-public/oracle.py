"""Extract only public answer and aggregate paid/event count from a complete wire stream."""
import hashlib,json
def extract(lines):
    digest=hashlib.sha256(); n=events=0; paid=None; terminal=None
    for line in lines:
        digest.update(line);n+=len(line)
        if terminal is not None: raise ValueError("line after terminal")
        if not line.endswith(b'\n'):raise ValueError("incomplete line")
        row=json.loads(line)
        if row["kind"]=="private-event": 
            events+=1;paid=row["committed_pair"]
        elif row["kind"]=="pre-entry":terminal={"ending":"pre-entry","report":row["report"]}
        elif row["kind"]=="public-projection":
            p=row["projection"]
            if p.get("public_actions")!=[] or p.get("later_readable_state")!={}:raise ValueError("unexpected visible effects")
            terminal={k:v for k,v in p.items() if k in ("result","stop","failure","selected_debit","available")}
            terminal["ending"]="returned" if "result" in p else "failed" if "failure" in p else "cut" if "axis" in p["stop"] else "interrupted"
    if terminal is None:raise ValueError("no terminal")
    if paid is not None:terminal["paid"]=paid
    terminal["events"]=events
    return terminal,n,digest.hexdigest()
