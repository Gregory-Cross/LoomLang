# Reproduce
From parent scratch with sealed input tree from INPUT_BINDINGS, run serially under ulimit -v 1048576. EVALUATOR is pinned regular Linux binary SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad, LOCK shared lock. Per-child 1GiB, 5s, 8MB.
    python -B CARD/delivery/machines.py CARD
    python -B CARD/delivery/panel.py CARD > CARD/model.jsonl
    python -B CARD/delivery/native.py CARD EVALUATOR LOCK
    python -B CARD/delivery/controls.py CARD EVALUATOR LOCK
    python -B CARD/delivery/invalid.py
Generated starts are complete resolved E3 documents. panel.py imports bound 0344 model, not actual live runtime. NATIVE stores full paid call projections plus stdout SHA/bytes; reader raw dispatch parts concatenate in numeric order. Native stdout otherwise summarized, not full private capture archive. No repository writes.
