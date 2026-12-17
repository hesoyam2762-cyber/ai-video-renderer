import json,subprocess,pathlib
v=pathlib.Path('voice')
p=json.load(open(v/'words.json'))
raw=p['words'];first=15.92;tempo=.86;offset=.12
def f(t):return round((t-first)/tempo+offset,4)
for i,z in enumerate(raw):
 if z['word']=='fifty' and z['start'] is None:
  left=first+tempo*(raw[i-1]['start']-offset)+.18;right=raw[i+1]['start'];assert left<=right;z['start']=left;z['end']=right;z['range_method']='fifty expected between spoken anchors; confirm numerals by independent ASR'
 assert z['start'] is not None,z
 z['start']=f(z['start']);z['end']=f(z['end'])
 assert z['start']>=0 and z['end']<60
(v/'locked-words.json').write_text(json.dumps(raw,indent=2))
F='atrim=start=15.92,asetpts=PTS-STARTPTS,atempo=0.86,adelay=120,aresample=48000,apad=whole_dur=60,atrim=duration=60,loudnorm=I=-16:LRA=9:TP=-2.3,aresample=48000'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i','voice/voice.wav','-af',F,'-ar','48000','-c:a','flac','voice/voice-locked.flac'],check=True)
print(len(raw),raw[0],raw[-1])
