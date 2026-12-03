"""콘티 악보 PDF 만들기.

사용법: python3 -I build_conti_pdf.py conti.json 출력.pdf

conti.json 형식 (예시: 20261206_conti.json)
{
  "heading": "2026.12.06 대림절 2주 / 이사야 42:1-9",
  "team": "예능 J-Teen 고등부 찬양팀 HisTime",
  "songs": [
    {"title": "곡명", "key": "G", "yt": "https://youtu.be/...", "src": "출처 한 줄",
     "pages": [
       {"img": "악보이미지 경로", "pad_left": 0,
        "labels": [["V", x, y, 글자크기], ["C", x, y, 글자크기]]}
     ]}
  ]
}
- 표지에는 heading, team, "번호. 곡명  키"만 나온다.
- 악보 한 쪽 = 페이지 한 장. 위에 "번호. 곡명 (키)"와 유튜브 링크, 아래에 출처.
- labels: 구간 약자(I, V, PC, C, B ...)를 이미지 좌표(x, y, 원본 픽셀)에 흰 박스로 그린다.
  pad_left를 주면 이미지 왼쪽에 여백을 붙이고, 좌표는 여백을 포함한 기준이다.
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

FONT = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'


def load_page(pg):
    im = Image.open(pg['img']).convert('RGBA')
    pad = pg.get('pad_left', 0)
    bg = Image.new('RGB', (im.width + pad, im.height), 'white')
    bg.paste(im, (pad, 0), mask=im.split()[3])
    d = ImageDraw.Draw(bg)
    for text, x, y, size in pg.get('labels', []):
        f = ImageFont.truetype(FONT, size, index=0)
        l, t, r, b = d.textbbox((0, 0), text, font=f)
        p = max(3, size // 4)
        d.rectangle([x, y, x + (r - l) + 2 * p, y + (b - t) + 2 * p], fill='white', outline='black', width=max(1, size // 10))
        d.text((x + p - l, y + p - t), text, fill='black', font=f)
    return bg


def main(cfg_path, out):
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    pdfmetrics.registerFont(TTFont('K', FONT, subfontIndex=0))
    W, H = A4
    c = canvas.Canvas(out, pagesize=A4)
    c.setTitle(cfg['heading'])
    c.setFont('K', 22); c.drawString(50, H - 80, cfg['heading'])
    c.setFont('K', 13); c.drawString(50, H - 105, cfg.get('team', ''))
    y = H - 160
    for i, s in enumerate(cfg['songs'], 1):
        c.setFont('K', 16); c.drawString(50, y, f"{i}. {s['title']}  {s['key']}")
        y -= 40
    c.showPage()
    for i, s in enumerate(cfg['songs'], 1):
        n = len(s['pages'])
        for j, pg in enumerate(s['pages'], 1):
            c.setFont('K', 14)
            c.drawString(30, H - 30, f"{i}. {s['title']}  ({s['key']})" + (f"  {j}/{n}" if n > 1 else ''))
            c.setFont('K', 9); c.drawRightString(W - 30, H - 30, s.get('yt', ''))
            bg = load_page(pg)
            r = min((W - 40) / bg.width, (H - 70) / bg.height)
            w, h = bg.width * r, bg.height * r
            c.drawImage(ImageReader(bg), (W - w) / 2, H - 45 - h, w, h)
            c.setFont('K', 8); c.drawString(30, 12, '출처: ' + s.get('src', ''))
            c.showPage()
    c.save()


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
