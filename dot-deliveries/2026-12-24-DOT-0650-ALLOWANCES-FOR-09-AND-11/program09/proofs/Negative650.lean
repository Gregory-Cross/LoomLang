import NegHelpers650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 100000
set_option maxHeartbeats 100000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def ns (x:String):Site:=⟨"negative",x⟩
def sites (xs:List String)(i:Nat):Site:=ns (xs[i]?.getD "")

def prefixLenBill (B:Nat):Pair:=bill B 3 0 0 0 0 1 0 0+scalarBill B
def getVBill (B:Nat):Pair:=U+U+J B
def vertexCallBill (B:Nat):Pair:=bill B 3 0 0 0 0 0 0 0+vertexBill B
def cycleLenBill (B:Nat):Pair:=bill B 4 0 0 0 1 1 0 0+scalarBill B
def costBill (B:Nat):Pair:=bill B 5 0 0 0 2 0 0 0+scalarBill B
def postBill (B k:Nat):Pair:=(walkSubLocal B+boundedBill B k)+(endTestBill B+U+U)
def cycleBill (B kc kp:Nat):Pair:=(walkPlainLocal B+boundedBill B kc)+(endTestBill B+U+(costBill B+U+postBill B kp))
def preBill (B k kc kp:Nat):Pair:=(walkSubLocal B+boundedBill B k)+(endTestBill B+U+cycleBill B kc kp)
def negBodyBill (B k kc kp:Nat):Pair:=prefixLenBill B+U+(getVBill B+(vertexCallBill B+U+(cycleLenBill B+U+preBill B k kc kp)))
def negativeBill (B k kc kp:Nat):Pair:=bill B 90 0 0 2 10 5 0 0+scale 9 (scalarBill B)+vertexBill B+
 boundedBill B k+boundedBill B kc+boundedBill B kp

theorem negBudget (B k kc kp:Nat):negBodyBill B k kc kp≤negativeBill B k kc kp:=by
 simp [negBodyBill,preBill,cycleBill,postBill,prefixLenBill,getVBill,vertexCallBill,cycleLenBill,costBill,
   walkPlainLocal,walkSubLocal,endTestBill,negativeBill,bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def]
 omega

theorem twoCall {env:List Value}{p q b:Pair}{s:Site}{f:Nat}{l r:Expr}{x y v:Value}
 (hl:BExpr program env l x p)(hr:BExpr program env r y q)
 (hc:BCall program f [x,y] v b):
 BExpr program env (.call s f [l,r]) v (p+(q+⟨0,0⟩)+U+b):=
 BExpr.call (BArgs.cons hl (BArgs.cons hr (BArgs.nil _ _))) (leR _) hc

theorem lenTerm {B:Nat}{env:List Value}{e:Expr}{p:Pair}{s:Site}{xs:List Value}
 (h:BExpr program env e (.tuple xs) p)(hw:bits xs.length≤B):
 BExpr program env (.len s e) (.nat xs.length) (p+L B):=
 BExpr.len h (len_bound hw)

theorem negative_call (B n M s t v:Nat)(G:List Edges.Edge)(pre cyc post:List Nat)
 (hG:∀ e∈G,EdgeCap n M e)
 (hpids:∀ x∈pre,bits x≤B)(hcids:∀ x∈cyc,bits x≤B)(hqids:∀ x∈post,bits x≤B)
 (hs:s≤n)(ht:t≤n)(hn:bits n≤B)(hm:bits G.length≤B)(hM:bits M≤B)(hv:bits v≤B)
 (hpl:bits pre.length≤B)(hcl:bits cyc.length≤B)(hql:bits post.length≤B)
 (hpa:bits (pre.length*M)≤B)(hca:bits (cyc.length*M)≤B)(hqa:bits (post.length*M)≤B)(h6:bits 6≤B):
 ∃ out,BCall program 18 [gv G,.nat n,.nat G.length,.nat s,.nat t,.tuple [.nat 2,.nat v,nv pre,nv cyc,nv post]]
    out (negativeBill B pre.length cyc.length post.length):=by
 have hB:1≤B:=Nat.le_trans (by decide :1≤bits 6) h6
 have h1:bits 1≤B:=hB
 have h0:bits 0≤B:=hB
 have h2:bits 2≤B:=Nat.le_trans (bits_mono (by decide :2≤6)) h6
 have h3:bits 3≤B:=Nat.le_trans (bits_mono (by decide :3≤6)) h6
 have h4:bits 4≤B:=Nat.le_trans (bits_mono (by decide :4≤6)) h6
 have h5:bits 5≤B:=Nat.le_trans (bits_mono (by decide :5≤6)) h6
 have hlim:bits (n-1)≤B:=Nat.le_trans (bits_mono (Nat.sub_le _ _)) hn
 let cert:List Value:=[.nat 2,.nat v,nv pre,nv cyc,nv post]
 let e0:List Value:=[gv G,.nat n,.nat G.length,.nat s,.nat t,.tuple cert]
 let e1:List Value:=.empty::e0
 let e2:List Value:=.nat v::e1
 let e3:List Value:=.empty::e2
 let e4:List Value:=.empty::e3
 have hlen:BExpr program e0 (.len (ns "s002") (.loc (ns "s003") 5)) (.nat 5) (U+L B):=
   lenTerm (neg_loc rfl) (show bits cert.length≤B from h5)
 have prefixH:BExpr program e0 (.call (ns "s001") 8 [.len (ns "s002") (.loc (ns "s003") 5),.lit (ns "s004") (.nat 5)]) yes (prefixLenBill B):=by
   have hc:=twoCall (s:=ns "s001") hlen (neg_lit (s:=ns "s004") (v:=.nat 5)) (eq_call h5 h5)
   refine hc.weaken ?_
   simp [prefixLenBill,bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def] <;> omega
 have getVH:BExpr program e1 (.get (ns "s007") (.loc (ns "s008") 6) (.lit (ns "s009") (.nat 1))) (.nat v) (getVBill B):=
   negGetConst (vs:=cert) rfl rfl h1
 have vertH:BExpr program e2 (.call (ns "s011") 23 [.loc (ns "s012") 0,.loc (ns "s013") 3]) (flag (decide (1≤v∧v≤n))) (vertexCallBill B):=by
   have hc:=twoCall (s:=ns "s011") (neg_loc (s:=ns "s012") (i:=0) (env:=e2) (v:=.nat v) rfl) (neg_loc (s:=ns "s013") (i:=3) (v:=.nat n) rfl) (vertex_call hv hn hB)
   exact hc.weaken (by simp [vertexCallBill,bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def])
 have cycGet:BExpr program e3 (.get (ns "s019") (.loc (ns "s020") 8) (.lit (ns "s021") (.nat 3))) (nv cyc) (U+U+J B):=
   negGetConst (vs:=cert) rfl rfl h3
 have cycLen:BExpr program e3 (.len (ns "s018") (.get (ns "s019") (.loc (ns "s020") 8) (.lit (ns "s021") (.nat 3)))) (.nat cyc.length) (U+U+J B+L B):=
   by simpa using lenTerm (s:=ns "s018") cycGet (by simpa using hcl)
 have cycH:BExpr program e3
     (.call (ns "s016") 14 [.lit (ns "s017") (.nat 0),.len (ns "s018") (.get (ns "s019") (.loc (ns "s020") 8) (.lit (ns "s021") (.nat 3)))])
     (flag (decide (0<cyc.length))) (cycleLenBill B):=by
   have hc:=twoCall (s:=ns "s016") (neg_lit (s:=ns "s017") (v:=.nat 0)) cycLen (lt_call h0 hcl)
   exact hc.weaken (by simp [cycleLenBill,bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def] <;> omega)
 have whole:∃ out,BExpr program e0 negativeBody out (negBodyBill B pre.length cyc.length post.length):=by
   unfold negativeBody negBodyBill
   apply negGuard prefixH (Or.inr (Or.inr rfl))
   intro _
   apply negLet getVH
   apply negGuard vertH (boolFlag _)
   intro hVert
   have hvOK:v≤n:=by
     by_cases h:1≤v∧v≤n
     · exact h.2
     · simp [flag,h,yes,no,truth,Value.empty] at hVert
   apply negGuard cycH (boolFlag _)
   intro _
   obtain ⟨preR,hpre,hpreCall⟩:=bounded_call B n M (n-1) s G pre hG hpids hs hn hm hpl hM hlim hpa h6
   let pp:=sites ["s024","s025","s026","s027","s028","s029","s030","s031","s032","s033"]
   have hpreE:=negWalkSub_bound B n M s G pre preR e4 pp 4 6 9 5 7 2 cert rfl rfl rfl rfl rfl rfl hn h2 hB hpreCall
   let e5:List Value:=preR::e4
   let pe:=sites ["s035","s036","s037","s038","s039","s040","s041","s042","s043","s044","s045","s046","s047","s048"]
   have preEnd:=endpoint_call B n (pre.length*M) (pre.length*M) v 0 3 e5 pe preR hpre rfl rfl hn hv h6
   unfold preBill
   apply negLet hpreE
   apply negGuard preEnd (endFlag hpre)
   intro _
   let e6:List Value:=.empty::e5
   obtain ⟨cycR,hcyc,hcycCall⟩:=bounded_call B n M n v G cyc hG hcids hvOK hn hm hcl hM hn hca h6
   let cp:=sites ["s051","s052","s053","s054","s055","s056","s057","s058"]
   have hcycE:=negWalkPlain_bound B n M v G cyc cycR e6 cp 6 8 11 7 4 3 cert rfl rfl rfl rfl rfl rfl h3 hcycCall
   let e7:List Value:=cycR::e6
   let ce:=sites ["s060","s061","s062","s063","s064","s065","s066","s067","s068","s069","s070","s071","s072","s073"]
   have cycEnd:=endpoint_call B n (cyc.length*M) (cyc.length*M) v 0 5 e7 ce cycR hcyc rfl rfl hn hv h6
   unfold cycleBill
   apply negLet hcycE
   apply negGuard cycEnd (endFlag hcyc)
   intro hCyc
   let e8:List Value:=.empty::e7
   rcases hcyc with hno|⟨z,a,b,hz,ha,hb,hr⟩
   · simp [hno,endTestValue,no,yes,truth,Value.empty,Value.none,option] at hCyc
   have hab:bits a≤B:=Nat.le_trans (bits_mono ha) hca
   have hbb:bits b≤B:=Nat.le_trans (bits_mono hb) hca
   have henv:e8[1]?=some (.tuple [.nat z,.nat a,.nat b]):=by
     simp [e8,e7,hr]
   have costA:BExpr program e8 (.get (ns "s077") (.loc (ns "s078") 1) (.lit (ns "s079") (.nat 1))) (.nat a) (U+U+J B):=negGetConst henv rfl h1
   have costB:BExpr program e8 (.get (ns "s080") (.loc (ns "s081") 1) (.lit (ns "s082") (.nat 2))) (.nat b) (U+U+J B):=negGetConst henv rfl h2
   have costH:BExpr program e8 (.call (ns "s076") 14 [.get (ns "s077") (.loc (ns "s078") 1) (.lit (ns "s079") (.nat 1)),.get (ns "s080") (.loc (ns "s081") 1) (.lit (ns "s082") (.nat 2))]) (flag (decide (a<b))) (costBill B):=
     (twoCall costA costB (lt_call hab hbb)).weaken (by simp [costBill,bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def] <;> omega)
   apply negGuard costH (boolFlag _)
   intro _
   let e9:List Value:=.empty::e8
   obtain ⟨postR,hpost,hpostCall⟩:=bounded_call B n M (n-1) v G post hG hqids hvOK hn hm hql hM hlim hqa h6
   let qp:=sites ["s085","s086","s087","s088","s089","s090","s091","s092","s093","s094"]
   have hpostE:=negWalkSub_bound B n M v G post postR e9 qp 9 11 14 10 7 4 cert rfl rfl rfl rfl rfl rfl hn h4 hB hpostCall
   let e10:List Value:=postR::e9
   let qe:=sites ["s096","s097","s098","s099","s100","s101","s102","s103","s104","s105","s106","s107","s108","s109"]
   have htB:bits t≤B:=Nat.le_trans (bits_mono ht) hn
   have postEnd:=endpoint_call B n (post.length*M) (post.length*M) t 0 14 e10 qe postR hpost rfl rfl hn htB h6
   unfold postBill
   apply negLet hpostE
   apply negGuard postEnd (endFlag hpost)
   intro _
   exact ⟨_,neg_lit⟩
 obtain ⟨out,hout⟩:=whole
 exact ⟨out,from_call (e:=negativeBody) rfl (hout.weaken (negBudget B pre.length cyc.length post.length))⟩

#print axioms negative_call
end LoomE3.Walk650
