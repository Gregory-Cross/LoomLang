import sys; from loomkit import start, run; import rivals, jobs12
f=rivals.FSM; bad=0
for e in list(range(0,70))+[10**6+k for k in range(20)]: bad += str(run(sys.argv[1], start(f, jobs12.hi(e), "a3b-pair"))["answer"]) != str(pow(3,e,17))
print("sixteen states: 90 exponents, wrong", bad); print({n: run(sys.argv[1], start(f, jobs12.hi(n), "a3b-pair"))["work"] for n in (8,16,32)})
