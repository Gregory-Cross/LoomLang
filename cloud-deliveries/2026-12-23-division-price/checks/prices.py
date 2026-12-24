"""The price of each event under the draft and under each change. PROPOSED prices. Takes a, b and the row from a record of the draft."""
def bits(x): return max(1, x.bit_length())
def work(row, a, b, x0=False, ch=frozenset()):
    """ch: 1 ours (2B+2K(B+1)+2b+3), 'r' the reader's change 1 (4B+..), 2 keep digits, 4 digits no step can read, 5 shl of zero."""
    p, alpha = bits(2*(a+b+2)), a+b
    if row == "mul.natural":
        R = a+b; T, g = (R+8*p, a*b+2*R) if 2 in ch else (8*p, 2*(a*b+R))
    elif row == "divmod.zero": R, T, g = 3, 0, 1; alpha = 0 if 4 in ch else alpha
    elif row == "divmod.short": R = a+4; T, g = 8*p, R; alpha = a if 4 in ch else alpha
    elif row == "divmod.funded":
        B, K, R = b+1, a-b+1, a+4
        one = B+K*(B+1)+b if 1 in ch else 2*B+K*(B+1)+b if "r" in ch else B+K*(3*B+1)+b
        T, g = (B+K+8*p, one+R) if 2 in ch else (B+8*p, 2*one+3)
    elif row == "shl.natural":
        if 5 in ch and x0: return a+b+1+12+1
        R = a+2**b-1; T, g = 4*bits(2*(R+2)), b+1+R
    elif row == "shr.natural":
        far = b > bits(a); l = 0 if b == 1 else 2**(b-1); R = 1 if far else max(1, a-l)
        T, g = 4*bits(2*(a+2)), (0 if far else b)+R
        if 4 in ch: alpha = 0 if far else b+R
    elif row in ("and.natural", "or.natural", "xor.natural"):
        R = min(a, b) if row[0] == "a" else max(a, b); T, g = 4*p, R+1
        if 4 in ch and row[0] == "a": alpha = 2*min(a, b)
    else: raise KeyError(row)
    return alpha+R+T+g
SETS = [("draft", set()), ("1r", {"r"}), ("1", {1}), ("2", {2}), ("1+2", {1, 2}), ("4", {4}), ("5", {5}), ("all", {1, 2, 4, 5})]
