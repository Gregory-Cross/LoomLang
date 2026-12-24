# Six page-only programs (x=7 unless given; no grant limits until stated)
1. main(x)=let a=⟨x,x⟩ in ⟨a,a⟩.
2. main(x)=⟨⟨x⟩,⟨x⟩⟩[0].
3. main(x)=let a=⟨x⟩ in i(x); i(y)=y.
4. main(x)=case o(x) of o(p)→⟨p⟩ else 0; case formation then subject discharge.
5. main(x)=length(⟨x⟩), L=3 (enough W,C); compare L=4.
6. main(x)=go(x,x); go(o(v),w)=go(v,⟨v⟩); go(a,z)=z; x=o(o(7)).
