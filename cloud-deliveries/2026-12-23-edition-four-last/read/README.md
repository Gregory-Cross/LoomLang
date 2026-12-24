# Edition 4, to read before it is frozen

Not frozen and not installed. These are the pages of edition 4 of Loom as they stand after the whole series of patches, copied so that anybody can read them. Start with [EDITION.md](EDITION.md).

| File | What | SHA-256 |
|---|---|---|
| [EDITION.md](EDITION.md) | the rules: the page itself | `5440d50502ef9ba8426cb838e4b23d4e1c5d4c32b8209ac34f6b3fe1781f7c04` |
| [MEMBERS.md](MEMBERS.md) | each member of a record, with its values | `39e18a14361c4aa9096349ac11d457a47d122ad76e9e2dc8590042eba00accc6` |
| [DIVISION-PRICE.md](DIVISION-PRICE.md) | why a long division costs what it costs | `b037d68cc28232921b4eff1937ea87c1c7099efb8ccab8e71981be33b8570e46` |
| [WORDS.md](WORDS.md) | words and worked prices | `23a7c28a3b6b97fcb685f1b6625559b1d08e1c0a61df063894ec5f4710e0145a` |
| [descriptor.json](descriptor.json) | prices and operations for programs | `f710a34be9c0699142fc6ef76c5bbe5489d4e0761cda597ba5ef549be6b6fc59` |
| [TESTS-README.md](TESTS-README.md) | the test set and its runner | `114501963a496b245cc62d7ac942d16363f936d5717642f361f3e427c6cc6949` |

- **Where a doubt helps most:** a sentence that can be read in two ways, a case that no sentence settles, a price that doesn't come out as the page says. Say which sentence, and the smallest start that shows it.
- **One thing isn't decided:** whether each division writes down `L`, the smaller of two lengths that stand beside it. Here it doesn't. [with-L.diff](with-L.diff) shows what else would stand there.
- Links to other folders don't lead anywhere from here: they are right in the place where the pages will stand, `compiler/m2/editions/E4`. Edition 3 lies on main, in `compiler/m2/editions/E3`.
- When a sentence changes, this folder is renewed. Its history shows what changed.
