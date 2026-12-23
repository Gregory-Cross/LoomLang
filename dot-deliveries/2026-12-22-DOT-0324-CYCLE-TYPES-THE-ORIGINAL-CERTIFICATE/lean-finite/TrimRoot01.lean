import CertificateEdges
namespace TrimRoot01
open CertificateCore
theorem root_3 : rootCover [(1,-1,3),(1,0,0),(1,0,2),(1,1,-1)] [3] [((1,-1,3),[1,2,0]),((1,0,0),[1,2,0]),((1,0,2),[2,0,1]),((1,1,-1),[2,0,1])] = true := by decide
#print axioms root_3
theorem root_33 : rootCover [(0,-1,0),(0,-1,2),(0,0,0),(0,1,0)] [3,3] [((0,-1,0),[3,0,4,1,5,2]),((0,-1,2),[2,3,5,4,1,0]),((0,0,0),[1,5,4,2,3,0]),((0,1,0),[5,3,0,4,1,2])] = true := by decide
#print axioms root_33
end TrimRoot01
