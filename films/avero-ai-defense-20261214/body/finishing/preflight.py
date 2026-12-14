"""Verify the independently bound render inputs before master assembly."""
import hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
IN=Path(os.environ.get("AVERO_INPUT","inputs"))
cfg=json.loads((ROOT/"master-plan.json").read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def get(folder,name):
    seq=list((IN/folder).rglob(name))
    assert len(seq)==1,(folder,name,seq)
    return seq[0]
def probe(p):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
items=cfg["artifact_sources"]
assert items[0][1]==0 and items[-1][2]==cfg["frames"]
assert all(x[2]==y[1] for x,y in zip(items,items[1:]))
assert cfg["releases"][0]==0 and cfg["releases"][-1]==cfg["frames"] and len(cfg["releases"])==6
for folder,a,b,_,_,name in items:
    clip=get(folder,name);streams=probe(clip)
    v=next(x for x in streams if x['codec_type']=='video')
    assert (int(v['nb_frames']),v['width'],v['height'],v['r_frame_rate'])==(b-a,1920,1080,'30/1')
    s=next(x for x in streams if x['codec_type']=='audio')
    assert abs(float(s['duration'])-(b-a)/30)<.04
    if a==0:
        assert b==cfg["opening_frames"]
        assert sha(clip)=="d0401b0cbad78e312876aa8ff4eeba3d901bd7452a456d68faf27b3136698f9b"
    else:
        v=json.loads(get(folder,"verification.json").read_text())
        assert v["ranges"]==20 and v["frames"]==b-a and v["sha256"]==sha(clip)
        assert [x["frame"] for x in v["frames_manifest"]]==list(range(a,b))
voice=get('voice','voice.wav');words=get('voice','words.json')
assert sha(voice)==cfg["voice_sha256"]==json.loads(words.read_text())["voice_sha256"]
patch=get('patch',cfg["patch"]["file"]);man=json.loads(get('patch',cfg["patch"]["map"]).read_text())
assert man["frames"]==cfg["patch"]["frames"] and man["sha256"]==sha(patch)
assert probe(patch)[0]["nb_frames"]==str(man["frames"])
patch_scope=json.loads((ROOT/"shot-corrections.json").read_text())
assert [(x["source"],x["frame"]) for x in man["frames_manifest"]]==[(x['block'],f) for x in patch_scope['edits'] for a,b in x['shots'] for f in range(a,b)]
print("Bound artifacts, render frame proofs, master timeline, and correction map agree.")
