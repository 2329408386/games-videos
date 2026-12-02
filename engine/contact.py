"""把多张截图拼成联系表，便于快速检查：python3 engine/contact.py out.png a.png b.png ... [--cols 3 --w 640]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
args = sys.argv[1:]
cols, w = 3, 640
if "--cols" in args: i = args.index("--cols"); cols = int(args[i + 1]); del args[i:i + 2]
if "--w" in args: i = args.index("--w"); w = int(args[i + 1]); del args[i:i + 2]
out, files = args[0], args[1:]
ims = [Image.open(f).convert("RGB") for f in files]
h = int(w * ims[0].height / ims[0].width)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * h), "white")
d = ImageDraw.Draw(sheet)
font = ImageFont.truetype(os.path.join(os.path.dirname(__file__), "fonts/LXGWWenKai-Regular.ttf"), 26)
for k, (im, f) in enumerate(zip(ims, files)):
    x, y = (k % cols) * w, (k // cols) * h
    sheet.paste(im.resize((w, h)), (x, y))
    d.rectangle([x, y, x + 150, y + 34], fill="black")
    d.text((x + 6, y + 2), os.path.basename(f).split("_")[-1].replace(".png", "s"), fill="yellow", font=font)
sheet.save(out)
print(out)
