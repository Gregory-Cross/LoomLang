import FinitePrefix650
import FiniteTail650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxHeartbeats 60000000
set_option maxRecDepth 50000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def finiteBill (B n k:Nat)(edge:Pair):Pair:=bill B 101 0 2 8 18 2 0 1+
 scale 10 (scalarBill B)+scale 2 (maskBill B n)+potBill B n+edge+boundedBill B k

def finEdgeLocal :Pair:=U+(U+(U+(U+(U+(U+⟨0,0⟩)))))+U -- argument reads plus actual call
-- six arguments and call; the published body uses six reads and reserves one branch literal.
def finEdgeCallBill (p:Pair):Pair:= finEdgeLocal + p
-- Directly matching the nested composition, without repeated branch enumeration.
def finWalkSubLocal (B:Nat):Pair:=bill B 8 0 0 1 1 0 0 0
theorem finWalkSub_bound (B n M start:Nat)(G:List Edges.Edge)(ids:List Nat)(out:Value)
 (env:List Value)(p:Nat→Site)(g m c ni v idx:Nat)(cert:List Value)
 (hg:env[g]?=some (gv G))(hm:env[m]?=some (.nat G.length))(hc:env[c]?=some (.tuple cert))
 (hn:env[ni]?=some (.nat n))(hv:env[v]?=some (.nat start))(hidx:cert[idx]?=some (nv ids))
 (hni:bits n≤B)(hbi:bits idx≤B)(h1:1≤B)
 (hcall:BCall program 1 [gv G,.nat G.length,nv ids,.nat (n-1),.nat start] out (boundedBill B ids.length)):
 BExpr program env (negWalkSubExpr p g m c ni v idx) out (finWalkSubLocal B+boundedBill B ids.length):=by
 have hget:=negGetConst (s:=p 3) (l:=p 4) (r:=p 5) hc hidx hbi
 have hsub:BExpr program env (.prim (p 6) .sub (.loc (p 7) ni) (.lit (p 8) (.nat 1))) (.nat (n-1)) (U+U+S B):=
   BExpr.prim (s:=p 6) (op:=.sub) (neg_loc hn) (neg_lit) (sub_bound hni h1)
 unfold negWalkSubExpr
 refine BExpr.weaken (BExpr.call (s:=p 0) (BArgs.cons (neg_loc hg) (BArgs.cons (neg_loc hm) (BArgs.cons hget (BArgs.cons hsub (BArgs.cons (neg_loc hv) (BArgs.nil _ _)))))) (leR _) hcall) ?_
 simp [finWalkSubLocal,bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def,callQuote,Quote.price,Quote.known];omega


def finEnd (B k:Nat):Pair:=subGetBill B+((finWalkSubLocal B+boundedBill B k)+finiteTailBill B)
def finAfterMasks (B k:Nat)(edge:Pair):Pair:=finMaskCheckBill B+U+(finMaskCheckBill B+U+(finMaskCheckBill B+U+(finMaskCheckBill B+U+
 (finPotCheckBill B+U+(finPotCheckBill B+U+(finEdgeCallBill edge+U+finEnd B k))))))
def finBodyBill (B n k:Nat)(edge:Pair):Pair:=prefixLenBill B+(getVBill B+(getVBill B+(getVBill B+
 (localCallBill (maskBill B n)+U+(localCallBill (maskBill B n)+U+(localCallBill (potBill B n)+U+finAfterMasks B k edge))))))
-- One extra fixed read conservatively separated if direct charge accounting requires it.
theorem finBudget (B n k:Nat)(edge:Pair):finBodyBill B n k edge≤finiteBill B n k edge:=by
 simp [finBodyBill,finAfterMasks,finEnd,finiteBill,prefixLenBill,getVBill,localCallBill,finMaskCheckBill,finPotCheckBill,finEdgeCallBill,finEdgeLocal,subGetBill,finWalkSubLocal,finiteTailBill,ftSumBill,endTestBill,bill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def]
 omega

theorem finite_call (B n M s t:Nat)(G:List Edges.Edge)(xs ys:List Nat)(ps:List (Nat×Nat))(ids:List Nat)
 (hG:∀ e∈G,EdgeCap n M e)(hids:∀ x∈ids,bits x≤B)
 (hX:∀ x∈xs,bits x≤B)(hY:∀ y∈ys,bits y≤B)(hP:∀ p∈ps,p.1≤M ∧ p.2≤M)
 (hxl:xs.length=n)(hyl:ys.length=n)(hpl:ps.length=n)
 (hs1:1≤s)(hs:s≤n)(ht1:1≤t)(ht:t≤n)
 (hn:bits n≤B)(hm:bits G.length≤B)(hM:bits M≤B)(hk:bits ids.length≤B)
 (hCap:bits ((ids.length+1)*M)≤B)(hB:bits 6≤B)
 (ev:Value)(edge:Pair)(hEv:boolOut ev)(hEdge:BCall program 5 [gv G,.nat G.length,.nat 0,nv xs,nv ys,pvs ps] ev edge):
 ∃ v,BCall program 9 [gv G,.nat n,.nat G.length,.nat s,.nat t,.tuple [.nat 0,nv xs,nv ys,pvs ps,nv ids]] v (finiteBill B n ids.length edge):=by
 have hb1:1≤B:=hsmall (by decide : 1≤6) hB
 have h0:bits 0≤B:=hb1
 have h1:bits 1≤B:=hb1
 have h2:bits 2≤B:=hsmall (by decide : 2≤6) hB
 have h3:bits 3≤B:=hsmall (by decide : 3≤6) hB
 have h4:bits 4≤B:=hsmall (by decide : 4≤6) hB
 have h5:bits 5≤B:=hsmall (by decide : 5≤6) hB
 have hsB:bits s≤B:=hsmall hs hn
 have htB:bits t≤B:=hsmall ht hn
 have hlim:bits (n-1)≤B:=hsmall (Nat.sub_le _ _) hn
 have hcap0:bits (ids.length*M)≤B:=hsmall (Nat.mul_le_mul_right M (by omega)) hCap
 have hxs:s-1<xs.length:=by omega
 have hxt:t-1<xs.length:=by omega
 have hys:s-1<ys.length:=by omega
 have hyt:t-1<ys.length:=by omega
 have hps:s-1<ps.length:=by omega
 have hpt:t-1<ps.length:=by omega
 let sp:=atP ps (s-1)
 let tp:=atP ps (t-1)
 have hSp:sp∈ps:=by simp [sp,atP,List.getElem?_eq_getElem hps,List.getElem_mem]
 have hTp:tp∈ps:=by simp [tp,atP,List.getElem?_eq_getElem hpt,List.getElem_mem]
 have hsa:=hsmall (hP sp hSp).1 hM
 have hsb:=hsmall (hP sp hSp).2 hM
 have haPlus:bits (ids.length*M+tp.2)≤B:=hsmall (by have h:= (hP tp hTp).2;rw [Nat.succ_mul];omega) hCap
 have hbPlus:bits (ids.length*M+tp.1)≤B:=hsmall (by have h:= (hP tp hTp).1;rw [Nat.succ_mul];omega) hCap
 obtain ⟨rS,hrS,hmaskS⟩:=mask_call B n xs hxl hX hn hB
 obtain ⟨rT,hrT,hmaskT⟩:=mask_call B n ys hyl hY hn hB
 obtain ⟨rP,hrP,hpot⟩:=pot_call B n ps hpl (fun p hp=>⟨hsmall (hP p hp).1 hM,hsmall (hP p hp).2 hM⟩) hn hB
 obtain ⟨rW,hrW,hwalk⟩:=bounded_call B n M (n-1) s G ids hG hids hs hn hm hk hM hlim hcap0 hB
 let cert:List Value:=[.nat 0,nv xs,nv ys,pvs ps,nv ids]
 let e0:List Value:=[gv G,.nat n,.nat G.length,.nat s,.nat t,.tuple cert]
 let e1:List Value:=.empty::e0
 let e2:List Value:=nv xs::e1
 let e3:List Value:=nv ys::e2
 let e4:List Value:=pvs ps::e3
 let e5:List Value:=.empty::e4
 let e6:List Value:=.empty::e5
 let e7:List Value:=.empty::e6
 let e8:List Value:=.empty::e7
 let e9:List Value:=.empty::e8
 let e10:List Value:=.empty::e9
 let e11:List Value:=.empty::e10
 let e12:List Value:=.empty::e11
 let e13:List Value:=.empty::e12
 let e14:List Value:=.empty::e13
 let e15:List Value:=pv tp::e14
 let e16:List Value:=rW::e15
 have hlen:BExpr program e0 (.len (finSiteP "s002") (.loc (finSiteP "s003") 5)) (.nat 5) (U+L B):=
   lenTerm (neg_loc rfl) (show bits cert.length≤B from h5)
 have prefixH:BExpr program e0 (.call (finSiteP "s001") 8 [.len (finSiteP "s002") (.loc (finSiteP "s003") 5),.lit (finSiteP "s004") (.nat 5)]) yes (prefixLenBill B):=by
   exact (twoCall hlen (neg_lit (v:=.nat 5)) (eq_call h5 h5)).weaken (by simp [prefixLenBill,bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def] <;> omega)
 have getS:BExpr program e1 (.get (finSiteP "s007") (.loc (finSiteP "s008") 6) (.lit (finSiteP "s009") (.nat 1))) (nv xs) (getVBill B):=negGetConst (vs:=cert) rfl rfl h1
 have getT:BExpr program e2 (.get (finSiteP "s011") (.loc (finSiteP "s012") 7) (.lit (finSiteP "s013") (.nat 2))) (nv ys) (getVBill B):=negGetConst (vs:=cert) rfl rfl h2
 have getP':BExpr program e3 (.get (finSiteP "s015") (.loc (finSiteP "s016") 8) (.lit (finSiteP "s017") (.nat 3))) (pvs ps) (getVBill B):=negGetConst (vs:=cert) rfl rfl h3
 have maskS:=finLocalCall (env:=e4) (s:=finSiteP "s019") (a:=finSiteP "s020") (b:=finSiteP "s021") (i:=2) (j:=5) rfl rfl hmaskS
 have maskT:=finLocalCall (env:=e5) (s:=finSiteP "s024") (a:=finSiteP "s025") (b:=finSiteP "s026") (i:=2) (j:=6) rfl rfl hmaskT
 have potH:=finLocalCall (env:=e6) (s:=finSiteP "s029") (a:=finSiteP "s030") (b:=finSiteP "s031") (i:=2) (j:=7) rfl rfl hpot
 have m1:=finMaskCheck (env:=e7) (p:=fsSeqP ["s034","s035","s036","s037","s038","s039","s040"]) (a:=5) (b:=10) rfl rfl hsB hb1 (getN xs _ hxs) (hX _ (atN_mem xs _ hxs))
 have m2:=finMaskCheck (env:=e8) (p:=fsSeqP ["s043","s044","s045","s046","s047","s048","s049"]) (a:=6) (b:=12) rfl rfl htB hb1 (getN xs _ hxt) (hX _ (atN_mem xs _ hxt))
 have m3:=finMaskCheck (env:=e9) (p:=fsSeqP ["s052","s053","s054","s055","s056","s057","s058"]) (a:=6) (b:=12) rfl rfl hsB hb1 (getN ys _ hys) (hY _ (atN_mem ys _ hys))
 have m4:=finMaskCheck (env:=e10) (p:=fsSeqP ["s061","s062","s063","s064","s065","s066","s067"]) (a:=7) (b:=14) rfl rfl htB hb1 (getN ys _ hyt) (hY _ (atN_mem ys _ hyt))
 have p1:=finPotCheck (env:=e11) (p:=fsSeqP ["s070","s071","s072","s073","s074","s075","s076","s077","s078"]) (a:=7) (b:=14) rfl rfl hsB hb1 h0 (getP ps _ hps) rfl hsa
 have p2:=finPotCheck (env:=e12) (p:=fsSeqP ["s081","s082","s083","s084","s085","s086","s087","s088","s089"]) (a:=8) (b:=15) rfl rfl hsB hb1 h1 (getP ps _ hps) rfl hsb
 have eCall:BExpr program e13 (.call (finSiteP "s092") 5 [.loc (finSiteP "s093") 13,.loc (finSiteP "s094") 15,.lit (finSiteP "s095") (.nat 0),.loc (finSiteP "s096") 11,.loc (finSiteP "s097") 10,.loc (finSiteP "s098") 9]) ev (finEdgeCallBill edge):=
   BExpr.call (BArgs.cons (neg_loc rfl) (BArgs.cons (neg_loc rfl) (BArgs.cons neg_lit (BArgs.cons (neg_loc rfl) (BArgs.cons (neg_loc rfl) (BArgs.cons (neg_loc rfl) (BArgs.nil _ _))))))) (leR _) hEdge
 have tgt:=finSubGet (env:=e14) (p:=fsSeqP ["s101","s102","s103","s104","s105"]) (a:=10) (b:=18) rfl rfl htB hb1 (getP ps _ hpt)
 have wCall:=finWalkSub_bound B n M s G ids rW e15 (fsSeqP ["s107","s108","s109","s110","s111","s112","s113","s114","s115","s116"]) 15 17 20 16 18 4 cert rfl rfl rfl rfl rfl rfl hn h4 hb1 hwalk
 have whole:∃ v,BExpr program e0 finiteBody v (finBodyBill B n ids.length edge):=by
   unfold finiteBody finBodyBill finAfterMasks finEnd
   apply finGuardKnown prefixH
   apply negLet getS
   apply negLet getT
   apply negLet getP'
   apply negGuard maskS (boolToNeg hrS)
   intro _
   apply negGuard maskT (boolToNeg hrT)
   intro _
   apply negGuard potH (boolToNeg hrP)
   intro _
   apply negGuard m1 (boolFlag _)
   intro _
   apply negGuard m2 (boolFlag _)
   intro _
   apply negGuard m3 (boolFlag _)
   intro _
   apply negGuard m4 (boolFlag _)
   intro _
   apply negGuard p1 (boolFlag _)
   intro _
   apply negGuard p2 (boolFlag _)
   intro _
   apply negGuard eCall (boolToNeg hEv)
   intro _
   apply negLet tgt
   apply negLet wCall
   exact finiteTail_call B n (ids.length*M) (ids.length*M) t e16 rW tp hrW rfl rfl rfl hn htB haPlus hbPlus hB
 obtain ⟨v,hv⟩:=whole
 exact ⟨v,from_call (e:=finiteBody) rfl (hv.weaken (finBudget B n ids.length edge))⟩
#print axioms finBudget
#print axioms finite_call
end LoomE3.Walk650
