# -*- coding: utf-8 -*-
"""Малює обкладинку репозиторію (GitHub social preview, 1280x640) -> images/social-preview.png.
Потрібен Pillow і шрифти Segoe UI (Windows)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1280, 640
BG, KEY, HOME, TEXT, DIM, ACCENT = "#14161a", "#262a31", "#1d3f66", "#f2f2f2", "#9aa3af", "#ffd54a"
LEFT = ["  Я Й П Ц З", "Є И В Т С Р", "  Ж К Д Б Ч"]
RIGHT = ["Г Л У І Щ Ї", "Х Н О А Е Ю", "Ш М , . Ь Ф"]


def font(size, bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if bold else "segoeui.ttf"), size)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, 8], fill="#0057b7")
d.rectangle([0, 8, W, 16], fill="#ffd700")
d.text((64, 52), "Evelina", font=font(84, True), fill=TEXT)
d.text((64, 150), "Ergonomic Ukrainian keyboard layout", font=font(38), fill=TEXT)
d.text((64, 200), "Ергономічна українська розкладка для спліт-клавіатур", font=font(28), fill=DIM)

size, gap, top = 62, 8, 290
def draw_half(rows, x0):
    for r, row in enumerate(rows):
        cells = [row[i] for i in range(0, len(row), 2)]
        for c, ch in enumerate(cells):
            if ch == " ":
                continue
            x, y = x0 + c * (size + gap), top + r * (size + gap)
            d.rounded_rectangle([x, y, x + size, y + size], radius=12, fill=HOME if r == 1 else KEY)
            f = font(30, True)
            w = d.textlength(ch, font=f)
            d.text((x + (size - w) / 2, y + 10), ch, font=f, fill=TEXT)

draw_half(LEFT, 64)
draw_half(RIGHT, 64 + 6 * (size + gap) + 44)

x = 1115
d.text((x, 270), "1.96%", font=font(62, True), fill=ACCENT, anchor="ma")
d.text((x, 345), "same-finger bigrams", font=font(22), fill=TEXT, anchor="ma")
d.text((x, 376), "ЙЦУКЕН: 18.3%", font=font(22), fill=DIM, anchor="ma")
d.text((x, 430), "58%", font=font(54, True), fill=ACCENT, anchor="ma")
d.text((x, 496), "on the home row", font=font(22), fill=TEXT, anchor="ma")

d.text((64, 570), "Vial  ·  QMK  ·  ZMK  ·  Windows  ·  Linux  ·  macOS", font=font(28, True), fill=TEXT)
d.text((W - 64, 574), "github.com/vasyl-tihai/eva-keyboard-layout-ua", font=font(22), fill=DIM, anchor="ra")
out = os.path.join(ROOT, "images", "social-preview.png")
img.save(out)
print(out, img.size)
