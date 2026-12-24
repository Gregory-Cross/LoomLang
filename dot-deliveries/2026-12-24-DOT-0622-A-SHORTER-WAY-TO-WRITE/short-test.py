"""Small locally runnable regression test of the proposed short-form tool."""
import unittest
import short as S
class Test(unittest.TestCase):
 def test_guard(self):
  d,m,_=S.expand('''entry f
pool one 1
pool two 2
def f(p) = r
r = if a < b then yes else no
a = local f.p
b = literal two
yes = literal one
no = literal two
end
''')
  t=d['program']['definitions']['f']['sites']
  self.assertEqual(t['r'],['case_of','r_guard','order',[[0,'yes']],'no'])
  self.assertEqual(t['r_guard'],['prim','compare',['a','b']])
  self.assertIn('/program/definitions/f/sites/r_guard',m['5'])
 def test_range(self):
  d,m,_=S.expand('''entry sum
pool zero 0
pool one 1
fold-range sum(n) add zero one zero
''')
  f=d['program']['definitions']['sum'];self.assertEqual(f['root'],'look')
  self.assertEqual(f['sites']['dec'],['prim','sub',['n2','one']])
  self.assertEqual(f['sites']['tail'],['call','sum',['dec']])
  self.assertIn('/program/definitions/sum/sites/tail',m['4'])
 def test_tuple(self):
  d,_,_=S.expand('''entry main
pool zero 0
pool one 1
def main(p) = r
r = call walk a b
a = local main.p
b = literal zero
end
fold-tuple walk(t,i) add zero one zero
''')
  f=d['program']['definitions']['walk'];self.assertEqual(f['sites']['field'],['get','t2','i2'])
  self.assertEqual(f['sites']['tail'],['call','walk',['t3','inc']])
 def test_collision(self):
  d,_,_=S.expand('''entry sum
pool zero 0
pool one 1
fold-range sum(a) add zero one zero
''')
  f=d['program']['definitions']['sum'];self.assertIn('a_1',f['sites']);self.assertNotIn('a',f['sites'])
  self.assertEqual(f['sites']['test'],['prim','compare',['a_1','b']])
 def test_bad_numeral(self):
  with self.assertRaisesRegex(S.Refusal,'expected a natural numeral'):
   S.expand('entry f\npool zero -0\ndef f(x) = a\na = literal zero\nend\n')
 def test_bad_tree(self):
  with self.assertRaisesRegex(S.Refusal,'site reused'):
   S.expand('entry f\ndef f(x) = r\nr = tuple a a\na = local f.x\nend\n')
if __name__=='__main__':unittest.main()
