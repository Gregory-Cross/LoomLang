import Borrow
import Shelf.Table.General
import Shelf4.Reading
import Shelf4.Older
/-
For whoever copies `read` and `change` of program 14 into a program of their own for edition 4. The other proofs of Older.lean come over by a
theorem about whole programs of edition 3. This can't: a program for edition 4 may multiply. So the text of edition 3 is read where it stands and
checked here again, with edition 4's rules and prices (`borrow`, ../E4/Borrow.lean). What to show about your program, and what you get, says
../E3-shelf/Shelf/Table/General.lean; the names there begin with LoomE4 here.
-/
borrow "E3-shelf/Shelf/Table/Copy.lean" reading "LoomE3" as "LoomE4"
borrow "E3-shelf/Shelf/Table/Raw.lean" reading "LoomE3" as "LoomE4"
borrow "E3-shelf/Shelf/Table/Price.lean" reading "LoomE3" as "LoomE4"
borrow "E3-shelf/Shelf/Table/General.lean" reading "LoomE3" as "LoomE4"

/-- They are the two definitions of the shelf's program 14, as edition 4 reads it. -/
theorem LoomE4.TableShelf.sameTwo : LoomE3.TableShelf.program.on4.defs[4]? = some (LoomE4.TableShelf.readDef "read" 4) ∧
    LoomE3.TableShelf.program.on4.defs[5]? = some (LoomE4.TableShelf.changeDef "change" 5) := ⟨rfl, rfl⟩
