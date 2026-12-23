"""Mathematical witness data from cited publications, not a generator/search."""
def by_classes(n, classes):
    flat=[None]*n
    for c, group in enumerate(classes):
        for i in group:
            assert 1<=i<=n and flat[i-1] is None
            flat[i-1]=c
    assert None not in flat
    return flat
def extend(a):
    # [1,m] and its shift by 2m+1 retain old colors; middle [m+1,2m+1] is new.
    return a + [max(a)+1]*(len(a)+1) + a
S1=[0]; S2=extend(S1); S3=extend(S2)
S4=by_classes(44,[
 [1,3,5,15,17,19,26,28,40,42,44],
 [2,7,8,18,21,24,27,33,37,38,43],
 [4,6,13,20,22,23,25,30,32,39,41],
 [9,10,11,12,14,16,29,31,34,35,36]])
half5=by_classes(80,[
 [4,5,15,16,22,28,29,39,40,41,42,48,49,59],
 [2,3,8,14,19,20,24,25,36,46,47,51,62,73],
 [7,9,11,12,13,17,27,31,32,33,35,37,53,56,57,61,79],
 [1,6,10,18,21,23,26,30,34,38,43,45,50,54,65,74],
 [44,52,55,58,60,63,64,66,67,68,69,70,71,72,75,76,77,78,80]])
S5=half5+half5[::-1]
W3=[int(c) for c in '00110011']
W4=[int(c) for c in '0010001110100100011101101000111011']
W5=[int(c) for c in '100100001000011101000101101111011110001011101001000010000111010001011011110111100010111010010000100001110100010110111101111000101110100100001000011101000101101111011110001011100']
DATA=[('S1','schur',1,3,S1),('S2','schur',2,3,S2),('S3','schur',3,3,S3),('S4','schur',4,3,S4),('S5','schur',5,3,S5),('W3','vdw',2,3,W3),('W4','vdw',2,4,W4),('W5','vdw',2,5,W5)]
