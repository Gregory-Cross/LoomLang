import sys
k=int(sys.argv[1]);n=5*k
for i in range(n): print(''.join(str(int(i//5!=j//5 or (i-j)%5 in(1,4))) if i!=j else '0' for j in range(n)))
