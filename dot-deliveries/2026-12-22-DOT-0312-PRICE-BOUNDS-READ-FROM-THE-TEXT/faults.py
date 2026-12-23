"""Benign abstract price-rule perturbations; no runtime fault, no compiler mutation."""
# (id, row(s), coordinate W/C/E, shift lower/upper independently)
FAULTS=[
('F01-entry','top.entry',0,-1,-1),('F02-literal','literal.read',0,-1,-1),('F03-local','local.read',0,-1,-1),
('F04-call','call.ordinary',0,-1,-1),('F05-tuple-header','tuple.form',1,-1,-1),('F06-tuple-work','tuple.form',0,-1,-1),
('F07-case-work','case.form',0,-1,-1),('F08-case-cells','case.form',1,-1,-1),('F09-length-work','length.tuple',0,-1,-1),
('F10-length-cells','length.tuple',1,-1,-1),('F11-length-wrong','length.wrong-kind',0,-1,-1),
('F12-get-inside','get.inside',0,-1,-1),('F13-get-outside','get.outside',0,-1,-1),('F14-get-kind','get.wrong-kind',0,-1,-1),
('F15-add-work','add.natural',0,-1,-1),('F16-add-cells','add.natural',1,-1,-1),('F17-sub-work','sub.natural',0,-1,-1),('F18-sub-cells','sub.natural',1,-1,-1),
('F19-compare-same','compare.same-width',0,-1,-1),('F20-compare-different','compare.different-width',0,-1,-1),
('F21-add-wrong','add.wrong-kind',0,-1,-1),('F22-sub-wrong','sub.wrong-kind',0,-1,-1),('F23-compare-wrong','compare.wrong-kind',0,-1,-1),
('F24-tuple-loose','tuple.form',0,0,1),('F25-record-count','case.form',2,-1,-1),('F26-repeat-once',None,0,0,0),('F27-drop-call-failure',None,0,0,0)]
def policy(rowdef):
    _,target,k,dl,dh=rowdef
    def change(row,q):
        if row!=target:return q
        a=list(q[0]);b=list(q[1]);a[k]=max(0,a[k]+dl);b[k]=max(0,b[k]+dh);return tuple(a),tuple(b)
    return change
