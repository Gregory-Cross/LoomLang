"""Bound of PRICE.md with block sizes recounted in price.py."""
K={"allDraw":35,"allWin":51,"certScan":89,"check":158,"graphScan":126,"movesValid":57,"proofScan":310}
b=lambda n:n.bit_length() or 1
def bound(x):
    R,C,s,w=x; n=len(R); m=sum(len(r[2]) for r in R); B=b(n+1)+2
    E=1+K['check']+(n+1)*(K['graphScan']+K['certScan']+K['proofScan'])+(m+n)*(K['movesValid']+K['allWin']+K['allDraw'])
    return E*(5*B+4+4*b(4*B+4)),E*(B+1),E
