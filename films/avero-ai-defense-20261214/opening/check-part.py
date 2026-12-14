"""Verify frame identities before a shard may be encoded."""
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]);first,last=map(int,sys.argv[2:4])
files=sorted(root.glob('f*.png'))
if [p.name for p in files]!=[f'f{n:06d}.png' for n in range(first,last+1)]:raise ValueError('Missing or extra frame')
entries=[dict(frame=i,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for i,p in zip(range(first,last+1),files)]
Path(sys.argv[4]).write_text(json.dumps(entries))

