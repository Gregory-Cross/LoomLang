import CertificateEdges
namespace TrimRoot03
open CertificateCore
theorem root_6 : rootCover [(0,0,0),(0,1,0),(2,0,0)] [6] [((0,0,0),[1,5,4,2,0,3]),((0,1,0),[4,5,3,1,2,0]),((2,0,0),[1,2,5,4,0,3])] = true := by decide
#print axioms root_6
theorem root_7 : rootCover [(-1,-1,1),(-1,0,0),(1,0,0)] [7] [((-1,-1,1),[1,5,4,6,3,2,0]),((-1,0,0),[1,6,5,4,2,0,3]),((1,0,0),[1,4,6,5,2,0,3])] = true := by decide
#print axioms root_7
end TrimRoot03
