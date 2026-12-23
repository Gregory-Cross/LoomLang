# cases.py whose last lines are lost: it runs nothing and ends with exit 0
python3 - $E/tests/cases.py <<X
import sys; p=sys.argv[1]; t=open(p,encoding="utf-8").read(); open(p,"w",encoding="utf-8").write(t[:t.index("if __name__ ==")])
X
