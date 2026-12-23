import CertificateCore
namespace CertificateCore
abbrev Gadget := MapKey × List Nat × Nat × Nat

def edgeOK (src dst : List Triple) (parts : List Nat) (growth internal : Bool)
    (proofs : List Support) (gadgets : List Gadget) : Bool :=
  cover src dst proofs &&
  gadgets.all (fun (k,w,a,side) => (growth == (side != 0)) && gadgetOK parts side k w a internal) &&
  proofs.all (fun s => gadgets.any (fun g => g.1 == s.2.2))

def rootCover (S : List Triple) (parts : List Nat) (ws : List (Triple × List Nat)) : Bool :=
  ws.all (fun (s,w) => S.contains s && rootOK parts s w) &&
  S.all (fun s => ws.any (fun w => w.1 == s))


end CertificateCore
