import Shelf4.Reading
namespace LoomE4.Squares625
set_option maxRecDepth 10000
def aL : Expr := (.get ⟨"main","aL"⟩ (.loc ⟨"main","aLInput"⟩ 1) (.lit ⟨"main","aLIndex"⟩ (.nat 1)))
def aR : Expr := (.get ⟨"main","aR"⟩ (.loc ⟨"main","aRInput"⟩ 1) (.lit ⟨"main","aRIndex"⟩ (.nat 1)))
def bL : Expr := (.get ⟨"main","bL"⟩ (.loc ⟨"main","bLInput"⟩ 1) (.lit ⟨"main","bLIndex"⟩ (.nat 2)))
def bR : Expr := (.get ⟨"main","bR"⟩ (.loc ⟨"main","bRInput"⟩ 1) (.lit ⟨"main","bRIndex"⟩ (.nat 2)))
def fieldN : Expr := (.get ⟨"main","fieldN"⟩ (.loc ⟨"main","fieldNInput"⟩ 1) (.lit ⟨"main","fieldNIndex"⟩ (.nat 0)))
def squareA : Expr := (.prim ⟨"main","squareA"⟩ .mul (.get ⟨"main","aL"⟩ (.loc ⟨"main","aLInput"⟩ 1) (.lit ⟨"main","aLIndex"⟩ (.nat 1))) (.get ⟨"main","aR"⟩ (.loc ⟨"main","aRInput"⟩ 1) (.lit ⟨"main","aRIndex"⟩ (.nat 1))))
def squareB : Expr := (.prim ⟨"main","squareB"⟩ .mul (.get ⟨"main","bL"⟩ (.loc ⟨"main","bLInput"⟩ 1) (.lit ⟨"main","bLIndex"⟩ (.nat 2))) (.get ⟨"main","bR"⟩ (.loc ⟨"main","bRInput"⟩ 1) (.lit ⟨"main","bRIndex"⟩ (.nat 2))))
def sumNB : Expr := (.prim ⟨"main","sumNB"⟩ .add (.get ⟨"main","fieldN"⟩ (.loc ⟨"main","fieldNInput"⟩ 1) (.lit ⟨"main","fieldNIndex"⟩ (.nat 0))) (.prim ⟨"main","squareB"⟩ .mul (.get ⟨"main","bL"⟩ (.loc ⟨"main","bLInput"⟩ 1) (.lit ⟨"main","bLIndex"⟩ (.nat 2))) (.get ⟨"main","bR"⟩ (.loc ⟨"main","bRInput"⟩ 1) (.lit ⟨"main","bRIndex"⟩ (.nat 2)))))
def eqTest : Expr := (.prim ⟨"main","eqTest"⟩ .compare (.prim ⟨"main","squareA"⟩ .mul (.get ⟨"main","aL"⟩ (.loc ⟨"main","aLInput"⟩ 1) (.lit ⟨"main","aLIndex"⟩ (.nat 1))) (.get ⟨"main","aR"⟩ (.loc ⟨"main","aRInput"⟩ 1) (.lit ⟨"main","aRIndex"⟩ (.nat 1)))) (.prim ⟨"main","sumNB"⟩ .add (.get ⟨"main","fieldN"⟩ (.loc ⟨"main","fieldNInput"⟩ 1) (.lit ⟨"main","fieldNIndex"⟩ (.nat 0))) (.prim ⟨"main","squareB"⟩ .mul (.get ⟨"main","bL"⟩ (.loc ⟨"main","bLInput"⟩ 1) (.lit ⟨"main","bLIndex"⟩ (.nat 2))) (.get ⟨"main","bR"⟩ (.loc ⟨"main","bRInput"⟩ 1) (.lit ⟨"main","bRIndex"⟩ (.nat 2))))))
def sizeTest : Expr := (.prim ⟨"main","sizeTest"⟩ .compare (.len ⟨"main","size"⟩ (.loc ⟨"main","sizeInput"⟩ 0)) (.lit ⟨"main","three"⟩ (.nat 3)))
def invalid : Expr := (.lit ⟨"main","invalid"⟩ .none)
def body : Expr := .caseOf ⟨"main","root"⟩ sizeTest order [(1,eqTest)] (some invalid)
def mainDef : Def := ⟨"main",1,.plain body⟩
def program : Program := ⟨[],[mainDef],0⟩
theorem main_value (vs:List Value) : program.value 0 vs=ev program.value vs body := value_plain (d:=mainDef) rfl rfl
end LoomE4.Squares625
