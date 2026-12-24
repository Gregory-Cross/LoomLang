# Write a start, more briefly (proposed)

This is a small notation tool, not a new Loom edition. It writes exactly the old JSON. The evaluator reads that JSON, not shorthand. Work and construction still pay all original steps.

```text
start mine example
profile a4-pair
grant 200 30
input five
select main.sum 1
pool five 5
pool two 2
entry main
def main(x) = sum
sum = add left right
left = local main.x
right = literal two
end
```

Start names the batch and start. Grant is W work then C construction. Select names a **priced** definition.site and its visit for linked-exact (ordinary does not buy this observation); a guard/let is structural, so select its compare or a read instead. Run: python3 docs/start/short.py example.short example.json --map map.json. Then run the expanded file as in [RUN.md](RUN.md). See [the complete old JSON for this example](short-example-old.json) and [the exact short/old forms](SHORT-RULES.md).

Guards: test = compare a b; r = guard test order.1 then yes else no. order.0/1/2 means less/equal/greater. Else is another ordinal of the named choice, not a different choice. Or r = if a == b then yes else no unfolds a named fresh compare and structural guard. Every operand is its own written site.

Right folds: fold-range sum(n) add zero one zero; fold-tuple walk(t,i) add zero one zero. The labels are ZERO ONE SEED (0,1,zero in these examples); start tuple i at 0. They expand named recursive definitions with root look (all exact ordinary sites in the line map), not one paid operation. The tool prints continuation/terminal W and C formulas using the ordinary row prices; no hidden shortcut. Use [full rules](SHORT-RULES.md) for other forms, name clashes and binder scopes.
