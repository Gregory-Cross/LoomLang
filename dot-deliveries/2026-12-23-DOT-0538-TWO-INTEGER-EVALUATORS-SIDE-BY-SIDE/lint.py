'''Warn when the old sub receives potentially negative operands or may truncate.
Scope: directly resolved pool literal or admitted input operands; no claim on unknown values.'''
def warning(x,y):return x<0 or y<0 or x<y
if __name__=='__main__':
 import itertools,json
 ten=[(8,3),(7,7),(9,0),(2,5),(0,4),(1,9),(-3,5),(4,-2),(-6,-2),(-2,-9)]
 # Compare result differences on typographical substitutions, not all intentional natural saturation.
 wrong=lambda x,y: x<0 or y<0 or max(0,x-y)!=x-y
 def panel(cases):
  return {'size':len(cases),'warn':sum(warning(x,y) for x,y in cases),'actual_result_difference_or_wrong_kind':sum(wrong(x,y) for x,y in cases),'false_positive':sum(warning(x,y) and not wrong(x,y) for x,y in cases),'false_negative':sum(not warning(x,y) and wrong(x,y) for x,y in cases)}
 print(json.dumps({'ten':panel(ten),'grid':panel(list(itertools.product(range(-9,10),repeat=2))),'natural_grid':panel(list(itertools.product(range(10),repeat=2)))},indent=2))
