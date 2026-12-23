"""usage: extract.py SRC WORK. Unpacks the per-site ledger of 0365 to WORK/SITES.tsv."""
import sys,glob,gzip,base64
f=glob.glob(sys.argv[1]+'/0365*/dot-deliveries/*/SITE-COUNTS-00.gz.b64')[0]
open(sys.argv[2]+'/SITES.tsv','wb').write(gzip.decompress(base64.b64decode(open(f).read())))
