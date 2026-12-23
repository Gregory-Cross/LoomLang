import Init
namespace SignedOrder

def aBefore (m i m' i' : Int) : Prop := m' < m ∨ (m = m' ∧ i < i')
def bBefore (m i m' i' : Int) : Prop := m < m' ∨ (m = m' ∧ i' < i)
def zBefore (r m i r' m' i' : Int) : Prop := r' < r ∨ (r = r' ∧ aBefore m i m' i')

end SignedOrder
