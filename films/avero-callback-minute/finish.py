import os,subprocess,sys,json,wave,math,re
from pathlib import Path
import numpy as np
from film import transc_frames,ranges,SHOTS
voice=Path(sys.argv[1]); chunks=Path(sys.argv[2]); output=Path(sys.argv[3])
output.mkdir(parents=True,exist_ok=True)
cuts,tempo,offset,alignment=transc_frames(voice/"words.json")
def ff(*xs,**kw):
    return subprocess.run(['ffmpeg','-hide_banner','-v','error','-y',*map(str,xs)],check=True,**kw)
def probe(path,count=False):
    a= ['ffprobe','-v','error','-show_streams','-show_format','-of','json']
    if count:a+=['-count_frames']
    return json.loads(subprocess.check_output([*a,str(path)]))
digs=[]; listfile=output/'order.txt'
with listfile.open('w') as f:
    for lo,hi in ranges(cuts):
        m=list(chunks.rglob(f'{lo:04d}-{hi:04d}.mp4'))
        assert len(m)==1,(lo,hi,m)
        info=probe(m[0])["streams"][0]
        assert int(info["nb_frames"])==hi-lo and (info["width"],info["height"],info["avg_frame_rate"])==(1920,1080,"30/1"),info
        f.write("file '"+str(m[0].resolve())+"'\n")
        digs.append((lo,hi))
rate=48000; N=60*rate
# At an exact source-second offset (inside the first word only if alignment made a mistake).
first=min(q["start"] for q in alignment["words"] if q["start"] is not None)
pre=max(0,first-.20)
delayed=max(0,round((pre/tempo+offset)*1000))
samples=ff('-i',voice/'voice.wav','-af',f'atrim=start={pre:.6f},asetpts=PTS-STARTPTS,atempo={tempo:.8f},adelay={delayed}:all=1,apad','-ar',rate,'-ac','1','-t','60','-f','f32le','-',stdout=subprocess.PIPE).stdout
v=np.frombuffer(samples,dtype='<f4').copy()
assert len(v)==N and 0.02<np.max(np.abs(v))<=1.05
x=np.arange(N)/rate
rng=np.random.default_rng(16)
music=np.zeros((N,2),np.float32)
# Original restrained continuous score, with a different harmony when the story turns to verification.
chords=[(48,55,62,69),(45,52,60,67),(43,50,59,64),(47,54,57,64),(42,49,57,64),
        (50,57,60,66),(48,55,62,69),(45,52,59,64),(43,50,57,62),(48,55,60,67)]
for i,start in enumerate(range(0,60,6)):
    idx=np.where((x>=max(0,start-.45))&(x<min(start+6.6,60)))[0]
    t=x[idx]-start
    env=np.clip((t+.45)/1.30,0,1)*np.clip((6.6-t)/1.20,0,1)
    for j,k in enumerate(chords[i]):
        hz=440*2**((k-69)/12)
        sig=(np.sin(math.tau*hz*t+.04*np.sin(2*t))+.22*np.sin(math.tau*hz*2*t))*.0045*env
        music[idx,0]+=sig*(.74+.05*j); music[idx,1]+=sig*(1.02-.07*j)
    for q in range(8):
        start2=start+q*.75
        ind=np.where((x>=start2)&(x<start2+.55))[0];t2=x[ind]-start2
        f=440*2**((chords[i][q%3]+12-69)/12)
        sig=np.sin(math.tau*f*t2)* (1-np.exp(-180*t2))*np.exp(-t2*12)*.0046
        music[ind,q%2]+=sig
effects=np.zeros_like(music)
def event(sec,kind):
    idx=np.where((x>=max(0,sec))&(x<min(60,sec+.52)))[0]
    t=x[idx]-sec
    if not len(idx):return
    env=(1-np.exp(-70*t))*np.exp(-11*t)
    noise=rng.normal(0,1,len(t))
    if kind=='hit':sig=np.sin(math.tau*(62-20*t)*t)*env*.026
    if kind=='air':sig=(noise*.003+np.sin(math.tau*(140+340*t)*t)*.011)*env
    if kind=='paper':sig=np.convolve(noise,[.17,.23,.2,.17,.13],mode='same')*env*.021
    if kind=='click':sig=np.sin(math.tau*1000*t)*np.exp(-t*70)*.022
    if kind=='glass':sig=(np.sin(math.tau*558*t)+np.sin(math.tau*807*t))*.009*env
    if kind=='rise':sig=np.sin(math.tau*(105+333*t)*t)*np.sin(np.pi*np.minimum(1,t/.52))*.010
    if kind=='tail':sig=(np.sin(math.tau*127*t)+noise*.11)*env*.012
    effects[idx,0]+=sig;effects[idx,1]+=.8*sig
for k,kind,bias in [(3,'glass',0),(6,'paper',.05),(7,'hit',.03),(8,'glass',.04),(10,'rise',-.45),(10,'air',0),(11,'paper',0),(12,'click',.08),(14,'glass',.11),(15,'click',.35),(17,'tail',.12)]:
    event(cuts[k]/30+bias,kind)
fades=np.minimum(1,np.minimum(x/.27,(60-x)/1.0))
music*=np.clip(fades,0,1)[:,None]
# Match narration around -20 dBFS RMS on voiced blocks; leave headroom and never drown speech.
blocks=v.reshape(-1,2400); energy=np.sqrt(np.mean(blocks**2,axis=1))
voiced=energy[energy>.025]
assert len(voiced)>50
gain=min(.22/np.max(np.abs(v)),.11/np.median(voiced))*1.6
v*=gain
ducker=np.interp(x,np.arange(len(energy))*.05,np.clip(1.0-energy*2.7,.58,1))
mixed=v[:,None]+music*ducker[:,None]+effects
assert np.max(np.abs(mixed))<.95
mix=output/'mix.wav'
with wave.open(str(mix),'wb') as wav:
    wav.setparams((2,2,rate,N,'NONE','not compressed'));wav.writeframes((mixed*32767).astype('<i2').tobytes())
master=output/'AVERO - The Callback Rule - 1 minute.mp4'
ff('-f','concat','-safe','0','-i',listfile,'-i',mix,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','112k','-movflags','+faststart','-map_metadata','-1',master)
q=probe(master,True)
ss=q['streams']; assert ss[0]['nb_read_frames']=='1800' and ss[0]['width']==1920 and ss[0]['height']==1080 and ss[0]['avg_frame_rate']=='30/1' and ss[1]['codec_type']=='audio' and abs(float(q['format']['duration'])-60)<.05,q
assert master.stat().st_size<=20971520,master.stat().st_size
ff('-i',master,'-f','null','-')
# Subtitle sentence groups from the verified spoken script; no text is baked in.
script=json.loads((Path(__file__).parent/'narration.json').read_text())['sections'][0]
phrases=[j.strip() for j in re.split(r'(?<=[.!?])\s+',script) if j.strip()]
def stamp(t):
    m=max(0,round(1000*t));h,r=divmod(m,3600000);n,r=divmod(r,60000);s,ms=divmod(r,1000);return f'{h:02}:{n:02}:{s:02},{ms:03}'
ii=0;ssout=[]
for phrase in phrases:
    words=re.findall(r"[^\W_]+(?:'[^\W_]+)*",phrase)
    subset=[q for q in alignment['words'][ii:ii+len(words)] if q['start'] is not None]; ii+=len(words)
    assert subset,phrase
    start=subset[0]['start']/tempo+offset;stop=subset[-1]['end']/tempo+offset
    ssout.append(f'{len(ssout)+1}\n{stamp(start)} --> {stamp(stop)}\n{phrase}\n')
assert ii==len(alignment['words'])
(output/'AVERO - The Callback Rule - EN.srt').write_text('\n'.join(ssout))
qc={"ranges":digs,"frames":1800,"video":"1920x1080 30fps","duration":q["format"]["duration"],"bytes":master.stat().st_size,
    "audio_peak":float(abs(mixed).max()),"voice_rms":float(np.sqrt(np.mean(v*v))),"music_rms":float(np.sqrt(np.mean(music*music))),
    "alignment_ratio":alignment["match_ratio"],"voice_sha256":alignment["voice_sha256"],"time_scale":tempo,
    "categories":{k:sum(cuts[i+1]-cuts[i] for i,q in enumerate(SHOTS) if q[1]==k) for k in ('live','still','gfx')},
    "cuts":cuts, "sources":"SOURCES.md"}
(output/'QC.json').write_text(json.dumps(qc,indent=2)); print(json.dumps(qc));listfile.unlink();mix.unlink()
