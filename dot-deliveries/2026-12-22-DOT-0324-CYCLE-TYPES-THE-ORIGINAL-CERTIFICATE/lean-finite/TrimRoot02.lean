import CertificateEdges
namespace TrimRoot02
open CertificateCore
theorem root_4 : rootCover [(0,0,0),(0,1,0),(2,0,0)] [4] [((0,0,0),[2,3,1,0]),((0,1,0),[3,2,0,1]),((2,0,0),[1,2,3,0])] = true := by decide
#print axioms root_4
theorem root_5 : rootCover [(-1,-1,1),(-1,0,0),(1,0,0)] [5] [((-1,-1,1),[3,0,4,2,1]),((-1,0,0),[3,2,4,1,0]),((1,0,0),[2,0,4,1,3])] = true := by decide
#print axioms root_5
end TrimRoot02
