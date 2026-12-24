import old_bound as B
for digits in (10,20,50,100,200):
 D=(10**digits-1).bit_length()
 c=B.components(D);allow=B.plus(c['check0'],B.times(4,c['leaf']),B.times(3,c['internal']),B.times(6,c['row']))
 # Extrapolation, not the proved bound. Prior 0581 median bound/paid 3.38/3.56.
 expected=(allow[0]*100//338,allow[1]*100//356)
 events=1000+48*3*D
 rec=events*(3500+10*digits)
 print(digits,D,*expected,*allow,events,rec)
