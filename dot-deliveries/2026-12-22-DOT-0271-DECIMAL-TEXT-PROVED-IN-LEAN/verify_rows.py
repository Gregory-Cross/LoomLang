"""Replay the supplied interval rows as proof premises, not by regenerating them."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
data=json.loads((P/"POWER-ROWS.json").read_text())
assert (data["precision"],data["B"],data["Q"],data["S"]) == (
    256,4294967296,23850053418134191015272426711,79228162514264337593543950336)
lean=(P/"DecimalText.lean").read_text()
for side,orient in (("lower",True),("upper",False)):
    prev=(0,0,1)
    for i,row in enumerate(data[side],1):
        assert row["i"]==i
        k,e,m=(row[key] for key in ("k","e","m"))
        j,f,n=(row[key] for key in ("j","f","n"))
        bit,s=(row[key] for key in ("bit","s"))
        assert (k,e,m)==prev
        assert bit in (0,1)
        assert j==k+k+bit
        assert f==e+e+s
        assert 0<=s<=260 and 0<n<2**256
        # Only few hundred-bit quantities are ever exponentiated.
        x=n*2**s
        y=m*m*10**bit
        assert (x<=y if orient else y<=x)
        lem="lowerRow" if orient else "upperRow"
        args=" ".join(f"({key}:={row[key]})" for key in ("k","e","m","j","f","n","s","bit"))
        assert f"{lem} {args}" in lean
        prev=(j,f,n)
    close=data[side+"_close"]
    j,f,n=prev
    assert (close["k"],close["e"],close["m"])==prev
    assert j==data["Q"]-(not orient)
    assert 0<=close["s"]<=256
    assert f+close["s"]==data["S"]==close["target"]
    assert (2**close["s"]<=n if orient else n<=2**close["s"])
    lem="lowerClose" if orient else "upperClose"
    args=" ".join(f"({key}:={close[key]})" for key in ("k","m","e","s","target"))
    assert f"{lem} {args}" in lean
    print(side,"chain",len(data[side]),"rows + close; PASS, Lean literal arguments match")
print("Premises replay PASS, not Lean elaboration or kernel acceptance.")
