import sys; from pathlib import Path
p=Path(sys.argv[1])/"Text/Right.lean"; s=p.read_text()
for a,b in [("receives_beside A T _ _ s1 List.nodup_range","receives_beside A T (fun j => vs[j]?) _ _ s1 List.nodup_range"),
 ("    exact ⟨⟨_, p1 j _ (List.getElem?_eq_getElem (by omega))⟩, by rw [cells1]⟩)","    exact ⟨⟨_, List.getElem?_eq_getElem (by omega), p1 j _ (List.getElem?_eq_getElem (by omega))⟩, by rw [cells1]⟩)"),
 ("    · next hj => rw [p1 j _ (List.getElem?_eq_getElem (by omega))]; exact (List.getElem?_eq_getElem _).symm\n","    · rfl\n")]:
    assert s.count(a)==1,a; s=s.replace(a,b)
p.write_text(s)
