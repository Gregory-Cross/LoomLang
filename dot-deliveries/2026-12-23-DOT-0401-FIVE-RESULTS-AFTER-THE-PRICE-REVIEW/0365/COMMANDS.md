Run from the card scratch directory containing verified inputs/ and delivery/. 
    (ulimit -v 1048576; timeout 120 python -B delivery/profile.py .)
    (ulimit -v 1048576; timeout 120 python -B delivery/count.py .)
    (ulimit -v 1048576; timeout 120 python -B delivery/rewrite.py .)
Raw per-site log written by profile; rewrite emits identical baseline ledger. Archive manifest describes exact replay of split log. Root reader independent command in reader/READ.md; relative source path in its original script expects reader sibling directory and card input tree, preserve that arrangement or set same bound path with unchanged bytes. No native commands invoked. SHA256 source verification before use, own program only scratch. 
