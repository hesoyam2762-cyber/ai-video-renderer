"""Integrity manifest; supplied output is successful only if each enumerated PNG is complete."""
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import zlib

d=Path(sys.argv[1]);a,b=int(sys.argv[2]),int(sys.argv[3])
table={}
for f in sorted(d.glob('*.png')):
    frame=int(f.stem[1:])
    assert a<=frame<=b, f
    v=f.read_bytes()
    assert v[:8]==b'\x89PNG\r\n\x1a\n',f
    assert struct.unpack_from('>2I',v,16)==(1920,1080),f
    pos=8
    while pos<len(v):
        size=struct.unpack_from('>I',v,pos)[0]
        if v[pos+4:pos+8]==b'IEND':
            assert size==0 and pos+12==len(v),f
            break
        pos+=12+size
    else: raise ValueError(f'Truncated frame: {f}')
    assert (zlib.crc32(v[-8:-4]) & 0xffffffff)==int.from_bytes(v[-4:],'big'),f
    table[f.name]=hashlib.sha256(v).hexdigest()
completed=len(table)==b-a+1
if '--checkpoint' in sys.argv:
    if table:(d/'checkpoint.json').write_text(json.dumps({'first':a,'last':b,'complete':completed,'sha256':table})+'\n')
    with open(os.environ['GITHUB_OUTPUT'],'a') as out:
        print('any='+str(bool(table)).lower(),file=out)
        print('ready='+str(completed).lower(),file=out)
else:
    assert completed,(a,b,len(table))
print(f'{a}..{b}: {len(table)}/{b-a+1} PNG frames valid')
