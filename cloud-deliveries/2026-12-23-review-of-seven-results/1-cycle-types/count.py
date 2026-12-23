"""usage: count.py RESULT-FOLDER. Which modules FullProof needs; size of each step of the proof."""
import sys,os,re
R=sys.argv[1]; order=[l.strip() for l in open(R+"/BUILD-ORDER.txt") if l.strip()]
T={os.path.basename(f)[:-5]:open(f"{R}/{f}").read() for f in order}
dep={n:[x for l in t.splitlines() if l.startswith("import ") for x in l.split()[1:]] for n,t in T.items()}
seen=set();st=["FullProof"]
while st:
    x=st.pop()
    if x in dep and x not in seen: seen.add(x);st+=dep[x]
th=lambda t:len(re.findall(r"^(?:private )?theorem ",t,re.M))
ln=lambda ns:sum(len(T[n].splitlines()) for n in ns)
print("modules",len(T),"lines",ln(T),"theorems",sum(map(th,T.values())))
print("needed by FullProof",len(seen),"lines",ln(seen),"not needed:",sorted(set(T)-seen))
steps={
"1 word: permutation, inv=maj":"WordLength WordRange WordNodup WordPermutation InvMap InvExtrema InvSnoc MajMap MajScan MajLast MajExtrema WordStat WitnessCore",
"2 points, sort, ranks":"PartLength LengthCore PointDefs PointId PointIndex PartNodup AllNodup PointsIds PointNodup PartMembership PointOrigin KeyInject KeyRel KeyTotal SortedPoints RankDefs RankLookup RankLabel RankOrder RankStrict KeyGroup",
"3 cycles of the successor":"LargeCycleDefs LargeCycleMembership LargeCycleStep LargeCyclePeriod LargeCycleAllPeriod PeakDefs PeakLarge PeakActualPart PeakTwoBase PeakTwoFind PeakTwoIndex PeakTwoStep PeakTwoActual PeakExactPartPeriod SuccessorClosed PeakEveryPeriod PeakPermutation FirstReturn PeakCycleLen TwoCountDefs TwoCount TwoDef TwoBlock TwoNoFixed IterAdd IterMultiple IterEq IterCommon OrbitDefs",
"4 monotone on two blocks":"KeyLex NegativeAA NegativeBB NegativeAB PositiveFZ PositiveZZ PositiveOrder PointClass ActualPointClass PeakPositive PeakNegativeLarge PeakTwoOrder PeakCrossA PeakCrossB PeakNegative PointValid PeakPhase PeakSignBase PeakZeroSign PeakSign PeakGroupClass PeakRankIndex PeakSorted ActualPeakSorted TwoOrderBase TwoIndexKey TwoOrder",
"5 word = reflected inverse":"BitPeak BitPeakMem SignedOrder SignedShift SignedEnds SignedAsymm BitPeakSorted FiniteSubset SortedUnique BitConjMin BitConjMax BitConj PeakBitEquality",
"6 periods carried to the word, histogram":"PermutationDomain ReflectClosed ReflectTwice ValueClosed ValueInjective IterDomain ConjStep ConjIter ConjPeriod WitnessCycleLen WitnessCycleLenActual PointLabelList LabelsDomain ReflectedLabels InflatedParts WitnessHistogram InflatedCount WitnessPeriodCount",
"7 orbit counting":"NodupCounting OrbitBlocks MappedCount "+" ".join(os.path.basename(f)[:-5] for f in order if f.startswith("orbit-helper")),
"8 statement and end":"Construct TargetReduction FullProof"}
used=set()
for k,v in steps.items():
    v=v.split(); assert not used&set(v),used&set(v); used|=set(v)
    print(f"{k}: modules {len(v)} lines {ln(v)} theorems {sum(th(T[n]) for n in v)}")
r=set(T)-used; print("rest",sorted(r),ln(r))
