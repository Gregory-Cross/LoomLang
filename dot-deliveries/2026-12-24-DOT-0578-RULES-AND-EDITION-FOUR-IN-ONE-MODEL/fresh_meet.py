import full,meeting_fresh,sys,json
for i in range(int(sys.argv[2]),int(sys.argv[3])):
 d=meeting_fresh.draw(i)
 for r in full.run_one(str(i),d,'meeting-fresh'):print(json.dumps(r,ensure_ascii=False,separators=(',',':')),flush=True)
