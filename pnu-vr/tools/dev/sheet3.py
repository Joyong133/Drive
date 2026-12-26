"""이름표 붙은 사진 모음: sheet3.py <결과.jpg> <열> <doors.json> <시작> <개수> [앞글자]"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
o, c, dj, a, n = sys.argv[1], int(sys.argv[2]), json.load(open(sys.argv[3])), int(sys.argv[4]), int(sys.argv[5]); pre = sys.argv[6] if len(sys.argv) > 6 else 'd_'
S = '/tmp/claude-0/s/083576543665/scratchpad/shots/sim/'; F = ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumSquareB.ttf', 15); L = dj[a:a + n]; w = 1900 // c; h = int(w * .625); R = -(-len(L) // c); im = Image.new('RGB', (w * c, h * R)); d = ImageDraw.Draw(im)
for i, q in enumerate(L):
    x, y = i % c * w, i // c * h
    try: im.paste(Image.open(f'{S}{pre}{q[0]}.jpg').resize((w - 3, h - 3), Image.LANCZOS), (x, y))
    except Exception as e: pass
    t = f'{q[0]} {q[1] or ""} {q[2]}'; d.rectangle((x, y, x + d.textlength(t, F) + 6, y + 19), fill=(0, 0, 0)); d.text((x + 3, y + 1), t, (255, 255, 90), F)
im.save(o, quality=88)
