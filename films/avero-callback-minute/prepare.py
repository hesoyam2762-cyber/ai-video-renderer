import os,json,re,subprocess,hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen,Request
from PIL import Image,ImageDraw,ImageFont
from html import unescape
M=Path(os.environ.get("MEDIA","media"));M.mkdir(exist_ok=True)
root=Path(__file__).parent
def get(r):
    dest=M/r["file"]; expected=r.get("sha256")
    if not dest.is_file():
        for i in range(3):
            try:
                with urlopen(Request(r["direct_url"],headers={"User-Agent":"AVERO editorial media preflight/1.0; public documentation and licensed stock"}),timeout=45) as h:
                    data=h.read()
                if expected and hashlib.sha256(data).hexdigest()!=expected:raise ValueError("unexpected source bytes")
                dest.write_bytes(data);break
            except Exception:
                if i==2:raise
    if expected:assert hashlib.sha256(dest.read_bytes()).hexdigest()==expected,dest
    if dest.suffix==".mp4":
        subprocess.run(["ffmpeg","-v","error","-threads","2","-i",str(dest),"-an","-frames:v","1","-f","null","-"],check=True)
    if dest.suffix==".jpg":
        with Image.open(dest) as im:im.verify()
    return str(dest.name)
catalog=json.load(open(root/"media.json"))["assets"]
with ThreadPoolExecutor(max_workers=5) as pool:
    print("verified downloads",list(pool.map(get,catalog)))
raw=(M/"hk-brief.htm").read_text()
raw=re.sub(r"\s+"," ",unescape(re.sub(r"<[^>]*>"," ",raw)))
phrases=["fabricate a pre-recorded video conference","gave authorisation to transfer funds","suffered a loss of about HK$200 million"]
assert all(p in raw for p in phrases), "Government text changed"
im=Image.new("RGB",(1728,438),"#F7F1E7");d=ImageDraw.Draw(im)
def f(sz,w):
    out=ImageFont.truetype(str(M/"plex.ttf"),sz)
    try:out.set_variation_by_axes([w,100])
    except ValueError:pass
    return out
d.rectangle((0,0,1728,22),fill="#102842")
d.text((36,56),"LCQ9  /  COMBATING FRAUDS INVOLVING DEEPFAKE",font=f(34,600),fill="#102842")
d.text((36,108),"VERBATIM EXCERPTS  •  JUNE 2024",font=f(28,500),fill="#244FE5")
d.rounded_rectangle((36,161,1656,379),radius=8,fill="#EFEBFF")
for i,p in enumerate(phrases):
    d.text((62,174+68*i),f"“{p}”",font=f(45,500),fill="#102842")
im.save(M/"case-page.png")
