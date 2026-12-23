LOOPS = {'jump, pair': "main(x) = go(x, <x,x>)\ngo(n,t) = case cmp(n,0) of order {1(e) -> t} else go(n-1, <n,t[0]>)",
         'jump, number only': "main(x) = go(x)\ngo(n) = case cmp(n,0) of order {1(e) -> n} else go(n-1)"}
