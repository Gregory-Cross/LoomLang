# sentences.py that prints nothing
python3 - $E/tests/sentences.py <<X
import sys; p=sys.argv[1]; t=open(p,encoding="utf-8").read(); open(p,"w",encoding="utf-8").write(t[:t.index("if __name__ ==")])
X
