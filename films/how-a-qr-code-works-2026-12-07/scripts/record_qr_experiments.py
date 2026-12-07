"""Record original experiments using a real QR encoder and OpenCV decoder."""
from pathlib import Path
import math
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import qrcode

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
(ASSETS / "video").mkdir(parents=True, exist_ok=True)
(ASSETS / "images").mkdir(parents=True, exist_ok=True)
WIDTH, HEIGHT, FPS = 1920, 1080, 30
PAPER = "#efeae0"
INK = "#201d18"
BLUE = "#2737c9"
RAIL = "#d4cbbd"
FONTS = Path("/usr/share/fonts/truetype/dejavu")
TITLE = ImageFont.truetype(str(FONTS / "DejaVuSans-Bold.ttf"), 83)
BODY = ImageFont.truetype(str(FONTS / "DejaVuSans.ttf"), 36)
MONO = ImageFont.truetype(str(FONTS / "DejaVuSansMono.ttf"), 28)
DECODER = cv2.QRCodeDetector()
PAYLOAD = "https://example.org/qr"
QR = qrcode.QRCode(version=3, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=16, border=4)
QR.add_data(PAYLOAD)
QR.make(fit=False)
MATRIX = np.array(QR.get_matrix(), dtype=np.uint8)
SYMBOL = np.repeat(np.repeat(255 * (1 - MATRIX), 18, axis=0), 18, axis=1)
ORIGIN = np.float32([[0, 0], [SYMBOL.shape[1]-1, 0], [SYMBOL.shape[1]-1, SYMBOL.shape[0]-1], [0, SYMBOL.shape[0]-1]])

def experiment_input(mode, phase):
    movement = math.sin(phase * math.pi) * 55
    tilt = 35 if mode in {"scan", "cover"} else 110
    return np.float32([[106+movement, 102+phase*43], [743-movement*.3, 92+tilt],
                       [726+movement*.4, 763-phase*52], [104-movement*.2, 745-tilt*.3]])

def sample(mode, phase):
    src = SYMBOL.copy()
    if mode == "cover":
        size = int(36 + 112*phase)
        src[337:337+size, 341:341+size] = 241
    if mode == "blocked":
        size = int(125 + 120*phase)
        src[70:70+size, 69:69+size] = 241
    transform = cv2.getPerspectiveTransform(ORIGIN, experiment_input(mode, phase))
    image = cv2.warpPerspective(src, transform, (840, 840), flags=cv2.INTER_NEAREST, borderValue=222)
    decoded, corners, _ = DECODER.detectAndDecode(image)
    return image, decoded, corners

TITLES = {
    "scan": ("A working scan", "CAMERA INPUT"), "locate": ("Locate the symbol", "POSITION & ORIENTATION"),
    "cover": ("Cover a small patch", "ERROR RECOVERY"), "blocked": ("Hide a corner", "DETECTION LIMIT"),
    "orientation": ("Corner coordinates", "FOUR-POINT DETECTION"), "guide": ("Map the tilted grid", "PERSPECTIVE CORRECTION"),
    "result": ("From grid to link", "DECODED PAYLOAD"),
}

def compose(mode, phase, result):
    image, decoded, corners = result
    title, label = TITLES[mode]
    modes = {
        "scan": ("#f0ebe1", "#332f2a", 130, 840),
        "locate": ("#d5cdc0", "#574a3b", 180, 770),
        "orientation": ("#e6decb", "#7d715e", 240, 700),
        "guide": ("#d2d3d9", "#3b414e", 175, 750),
        "cover": ("#a9a7ab", "#e7e1d7", 145, 835),
        "blocked": ("#a8a39b", "#302c2a", 120, 860),
        "result": ("#ccc9c1", "#665e52", 320, 618),
    }
    base, band, image_top, size = modes[mode]
    frame = Image.new("RGB", (WIDTH, HEIGHT), base)
    draw = ImageDraw.Draw(frame)
    left = 95 if mode in {"scan", "cover", "guide", "result"} else 985
    right = 1030 if left == 95 else 95
    draw.rectangle((0, 0, WIDTH, 85), fill=band)
    if mode in {"cover","guide"}:
        draw.rectangle((0, 887, WIDTH, HEIGHT), fill=band)
    if mode in {"orientation","result"}:
        draw.rectangle((left-38, 101, left+874, 955), fill="#bbad96")
    if mode == "blocked":
        draw.polygon(((0,850),(890,756),(890,1080),(0,1080)), fill="#d9cdb8")
    top_text = "#ffffff" if mode not in {"cover","orientation","result"} else "#171411"
    draw.text((96, 29), "QR / OPTICAL TEST BENCH", font=MONO, fill=top_text)
    draw.text((1470, 29), "LIVE DECODER" if mode in {"scan","locate","cover","blocked"} else "TEST CAPTURE", font=MONO, fill=top_text)
    draw.rectangle((left-2, image_top-2, left+size+2, image_top+size+2), fill=RAIL)
    frame.paste(Image.fromarray(image).convert("RGB").resize((size,size),Image.Resampling.NEAREST), (left, image_top))
    draw.text((right, 195), label, font=MONO, fill=BLUE)
    words = title.split()
    split = 2 if len(words) >= 3 else 1
    draw.multiline_text((right, 258), " ".join(words[:split]) + "\n" + " ".join(words[split:]), font=TITLE, fill=INK, spacing=4)
    draw.line((right, 544, right+745, 544), fill="#837b70", width=2)
    draw.text((right, 588), "DECODED" if decoded else "NO DECODE", font=MONO, fill=BLUE if decoded else INK)
    draw.text((right, 646), decoded or "A valid payload was not recovered.", font=BODY, fill=INK)
    draw.text((right, 795), "OPENCV QRCODEDETECTOR", font=MONO, fill=INK)
    draw.line((right, 841, right+600, 841), fill=RAIL, width=3)
    draw.line((right, 841, right+600*phase, 841), fill=BLUE, width=3)
    if corners is not None and mode in {"locate", "orientation", "guide"}:
        pts = [(left+size*float(x)/840, image_top+size*float(y)/840) for x,y in corners[0]]
        draw.line(pts+[pts[0]], fill=BLUE, width=3, joint="curve")
        for idx,(x,y) in enumerate(pts,1):
            draw.ellipse((x-8,y-8,x+8,y+8),fill=BLUE)
            draw.text((x+15,y-37),str(idx),font=MONO,fill=BLUE)
    return frame

def record(mode, frames):
    output = ASSETS / "video" / f"{mode}.mp4"
    process = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080",
         "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-threads", "3", "-preset", "fast",
         "-b:v", "4100k", "-minrate", "4100k", "-maxrate", "4100k", "-bufsize", "8200k",
         "-x264-params", "nal-hrd=cbr:force-cfr=1", "-pix_fmt", "yuv420p", str(output)],
        stdin=subprocess.PIPE,
    )
    for n in range(frames):
        phase = n/(frames-1)
        process.stdin.write(compose(mode, phase, sample(mode, phase)).tobytes())
    process.stdin.close()
    if process.wait():
        raise RuntimeError(f"Unable to record {mode}")

if __name__ == "__main__":
    cv2.setNumThreads(1)
    for mode, frames in [("scan",155),("locate",154),("cover",151),("blocked",167)]:
        record(mode, frames)
    for mode, phase in [("orientation",.3),("guide",.85),("result",.65)]:
        compose(mode,phase,sample(mode,phase)).save(ASSETS / "images" / f"{mode}.png")
