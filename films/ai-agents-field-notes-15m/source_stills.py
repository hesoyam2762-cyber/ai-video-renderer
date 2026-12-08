from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,re,subprocess,sys
plan,root=map(Path,sys.argv[1:])
files=sorted({p for row in json.loads(plan.read_text()) for p in row[4:6] if p.startswith("holo/")})
def fetch(s):
    if not re.fullmatch(r"holo/[a-z\d-]+/image_\d+\.webp",s):raise ValueError(s)
    f=root/s;f.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(["curl","-fsSL","--retry","2","--max-time","60","-o",str(f),
        "https://huggingface.co/datasets/Hcompany/trajectories/resolve/main/img/"+s.removeprefix("holo/")],check=True)
    return s
with ThreadPoolExecutor(5) as pool:
    print("Selected benchmark evidence:",list(pool.map(fetch,files)))
