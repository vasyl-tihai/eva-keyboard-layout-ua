# -*- coding: utf-8 -*-
"""
Аркуші для друку (A4, альбомна): шари Eva-4.0.vil, комбо, версії Евеліни, варіант
для звичайної клавіатури. Результат: print/evelina-4.0-print.pdf і print/*.png.
Плата — Corne v4 на 46 клавіш (3x6 + 2 внутрішні + 3 великі пальці на половину),
у натуральну величину: крок 19,05 мм, тому друкувати в масштабі 100 %.
Потрібен Pillow і шрифти Segoe UI (Windows).
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 2339, 1654            # A4 альбомна, 200 dpi
INK, DIM, LINE, HOME, CHG, EXTRA = "#111111", "#666666", "#333333", "#dbe9ff", "#ffe2b8", "#f0f0f0"

UA = dict(zip("KC_Q KC_W KC_E KC_R KC_T KC_Y KC_U KC_I KC_O KC_P KC_LBRACKET KC_RBRACKET KC_A KC_S KC_D KC_F KC_G KC_H KC_J KC_K KC_L KC_SCOLON KC_QUOTE KC_Z KC_X KC_C KC_V KC_B KC_N KC_M KC_COMMA KC_DOT KC_SLASH".split(),
              "Й Ц У К Е Н Г Ш Щ З Х Ї Ф І В А П Р О Л Д Ж Є Я Ч С М И Т Ь Б Ю .".split()))
UA_SHIFT = dict(zip("1234567890", '!"№;%:?*()'))
NAMES = {"KC_LALT": "Alt", "KC_RALT": "AltGr", "KC_LCTRL": "Ctrl", "KC_RCTRL": "Ctrl", "KC_LSHIFT": "Shift",
         "KC_SPACE": "Space", "KC_ENTER": "Enter", "KC_BSPACE": "Bksp", "KC_DELETE": "Del", "KC_TAB": "Tab",
         "KC_ESCAPE": "Esc", "KC_PSCREEN": "PrtSc", "KC_COPY": "Copy", "KC_PSTE": "Paste", "KC_TRNS": "", "KC_NO": "",
         "KC_MINUS": "-", "KC_EQUAL": "=", "KC_KP_EQUAL": "Num =", "KC_BSLASH": "\\", "KC_GRAVE": "'",
         "KC_QUOTE": "'", "KC_LBRACKET": "[", "KC_RBRACKET": "]", "KC_COMMA": ",", "KC_DOT": ".", "KC_SLASH": "/",
         "KC_SCOLON": ";", "M0": "УКР", "M1": "ENG", "M2": ","}


def font(size, bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if bold else "segoeui.ttf"), size)


def label(code, mode):
    """mode: 'ua' — шар шле коди в українську розкладку ОС; 'en' — латиниця."""
    if code == -1:
        return None
    if code.startswith("TO("):
        return "→ шар " + code[3:-1]
    if code.startswith("DF("):
        return "DF " + code[3:-1]
    if code.startswith("MO("):
        return "шар " + code[3:-1]
    if code.startswith("LSFT(KC_") and code[8:-1] in UA_SHIFT and mode == "ua":
        return UA_SHIFT[code[8:-1]]
    if mode == "ua" and code in UA:
        return UA[code]
    if code in NAMES:
        return NAMES[code]
    if code.startswith("KC_") and len(code) == 4:
        return code[3:]
    return code.replace("KC_", "")


def page(title, subtitle):
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((90, 60), title, font=font(64, True), fill=INK)
    d.text((90, 150), subtitle, font=font(32), fill=DIM)
    d.text((W - 90, H - 70), "github.com/vasyl-tihai/eva-keyboard-layout-ua", font=font(24), fill=DIM, anchor="ra")
    return img, d


U = 150                      # крок клавіш: 19,05 мм при 200 dpi
CAP = 138                    # ковпачок
STAG = [0.375, 0.375, 0.125, 0.0, 0.125, 0.25, 0.75]   # зсув колонок униз, у кроках; 7-ма — внутрішня пара
THUMBS = [(3.5, 3.27, 0), (4.62, 3.42, 15), (5.76, 3.66, 30)]   # центр x, y і нахил для лівої половини
RIGHT_X = W - 2 * 75 - 14 * U                                   # проміжок між половинами


def board_keys():
    """[(рядок, стовпець матриці, центр x, центр y, кут, вид)] для всіх 46 клавіш."""
    out = []
    mirror = lambda x: 14 * U + RIGHT_X - x
    for r in range(3):
        for c in range(6):
            x, y = (c + 0.5) * U, (r + 0.5 + STAG[c]) * U
            kind = "home" if r == 1 else "main"
            out.append((r, c, x, y, 0, kind))
            m = (3, 9 + r) if c == 0 else (r, 12 - c)     # права зовнішня колонка — у 4-му ряді матриці
            out.append((m[0], m[1], mirror(x), y, 0, kind))
    for r in range(2):                                    # внутрішні пари: ліворуч (3,0),(3,1), праворуч (0,6),(1,6)
        x, y = 6.5 * U, (r + 0.5 + STAG[6]) * U
        out.append((3, r, x, y, 0, "extra"))
        out.append((r, 6, mirror(x), y, 0, "extra"))
    for i, (tx, ty, ang) in enumerate(THUMBS):
        x, y = (tx + 0.5) * U, (ty + 0.5) * U
        out.append((3, 3 + i, x, y, ang, "extra"))
        out.append((3, 8 - i, mirror(x), y, -ang, "extra"))
    return out


def cap(text, fill, size=CAP, big=62):
    """Ковпачок із написом — окремою плиткою, щоб її можна було повернути."""
    s = 2
    im = Image.new("RGBA", (size * s, size * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 2, size * s - 3, size * s - 3], radius=18 * s, fill=fill, outline=LINE, width=3 * s)
    if text:
        fs = big if len(text) <= 2 else 36 if len(text) <= 5 else 27
        d.text((size * s / 2, size * s / 2), text, font=font(fs * s, True), fill=INK, anchor="mm")
    return im


def put(img, tile, cx, cy, ang=0):
    if ang:
        tile = tile.rotate(-ang, expand=True, resample=Image.BICUBIC)
    tile = tile.resize((tile.width // 2, tile.height // 2), Image.LANCZOS)
    img.paste(tile, (round(cx - tile.width / 2), round(cy - tile.height / 2)), tile)


def split_board(img, layer, mode, top=360):
    """Шар із .vil на справжній формі плати. Повертає центри клавіш за написом."""
    keys = board_keys()
    ImageDraw.Draw(img).text((90, H - 70), "Натуральна величина: друкувати в масштабі 100 % («Фактичний розмір»), A4 альбомна.", font=font(24), fill=DIM)
    for *_, x, y, ang, kind in keys:                      # силует корпусу
        base = Image.new("RGBA", ((CAP + 44) * 2,) * 2, (0, 0, 0, 0))
        ImageDraw.Draw(base).rounded_rectangle([0, 0, base.width - 1, base.height - 1], radius=40, fill="#e4e4e4")
        put(img, base, 75 + x, top + y, ang)
    pos = {}
    for mr, mc, x, y, ang, kind in keys:
        t = label(layer[mr][mc], mode)
        put(img, cap(t, {"home": HOME, "extra": EXTRA}.get(kind, "white")), 75 + x, top + y, ang)
        if t and kind != "extra":
            pos[t] = (75 + x, top + y)
    return pos


def grid_rows(img, d, x, y, left, right, u=92, changed=(), title=None):
    if title:
        d.text((x, y - 58), title, font=font(36, True), fill=INK)
    size = int(u * 0.92)
    for r in range(3):
        for row, side in ((left[r].split(), 0), (right[r].split(), 1)):
            for c, ch in enumerate(row):
                if ch == "-":
                    continue
                fill = CHG if ch in changed else HOME if r == 1 else "white"
                st = STAG[c] if side == 0 else STAG[5 - c]
                put(img, cap(ch, fill, size, 44), x + (c + 0.5 + side * 6.7) * u, y + (r + 0.5 + st) * u)


def main():
    vil = json.load(open(os.path.join(ROOT, "Eva-4.0.vil"), encoding="utf-8"))
    L = vil["layout"]
    pages = []

    img, d = page("Евеліна 4.0 — шар 0: українська", "Основний шар. Синім — домашній ряд. ОС має стояти на українській розкладці.")
    split_board(img, L[0], "ua")
    pages.append(("1-layer0-ua", img))

    img, d = page("Евеліна 4.0 — комбо (шар 0)", "Дві клавіші разом. Червона мітка стоїть між клавішами пари, на ній — результат. У+І тримати: шар цифр.")
    pos = split_board(img, L[0], "ua")
    out_names = {"KC_GRAVE": "'", "KC_MINUS": "-", "KC_NONUS_BSLASH": "Ґ", "LSFT(KC_BSLASH)": "/", "MO(2)": "цифри"}
    RED = "#c0392b"
    for cb in vil["combo"]:
        if cb[0] == "KC_NO":
            continue
        (x1, y1), (x2, y2) = sorted((pos[label(cb[0], "ua")], pos[label(cb[1], "ua")]))
        res = out_names.get(cb[4]) or label(cb[4], "ua")
        f = font(38 if len(res) < 3 else 28, True)
        tw = max(d.textlength(res, font=f), 22)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if x2 - x1 > 1.5 * U:                      # пара через клавішу: дужка над верхнім або під нижнім рядом
            sgn = -1 if y1 < 360 + 1.2 * U else 1
            edge = CAP / 2 - 4
            yy = (min(y1, y2) - CAP / 2 - 50) if sgn < 0 else (max(y1, y2) + CAP / 2 + 16)
            d.line([x1, y1 + sgn * edge, x1, yy, x2, yy, x2, y2 + sgn * edge], fill=RED, width=6, joint="curve")
            mx, my = (mx, yy) if sgn < 0 else (x1 + 44, yy + 14)
        elif len(res) > 2:                         # довгий напис — по верхньому краю пари
            my -= CAP / 2 - 12
        d.rounded_rectangle([mx - tw / 2 - 11, my - 25, mx + tw / 2 + 11, my + 25], radius=12, fill=RED)
        d.text((mx, my), res, font=f, fill="white", anchor="mm")
    pages.append(("2-combos", img))

    img, d = page("Евеліна 4.0 — шар 1: англійська (Canary)", "Вмикається макросом ENG зі службового шару (Ctrl+1 + шар 1).")
    split_board(img, L[1], "en")
    pages.append(("3-layer1-en", img))

    img, d = page("Евеліна 4.0 — шар 2: цифри й символи", "Тримати У+І (комбо) або «→ шар 2» зі службового. Порожні клавіші — як на шарі 0. З Shift: ! \" № ; % : ? * ( )")
    split_board(img, L[2], "ua")
    pages.append(("4-layer2-digits", img))

    img, d = page("Евеліна 4.0 — шар 7: службовий", "Вхід — клавіша «→ шар 7» під лівим великим пальцем. УКР / ENG перемикають мову й шар.")
    split_board(img, L[7], "ua")
    pages.append(("5-layer7-service", img))

    img, d = page("Евеліна 4.0 — шар 3", "Додатковий шар із твого файла (вхід зі службового шару).")
    split_board(img, L[3], "en")
    pages.append(("6-layer3", img))

    img, d = page("Версії Евеліни", "Помаранчевим — клавіші, змінені відносно попередньої версії. Синім — домашній ряд.")
    grid_rows(img, d, 90, 320, ["- Я Й П К Д", "Є И В Т С Р", "- Ж Ц З Б М"], ["Г Л У І Щ Ї", "Х Н О А Е Ю", "Ш Ч , . Ь Ф"], title="3.8")
    grid_rows(img, d, 90, 745, ["- Я Й П Ц З", "Є И В Т С Р", "- Ж К Д Б Ч"], ["Г Л У І Щ Ї", "Х Н О А Е Ю", "Ш М , . Ь Ф"], changed="МЧКЦДЗ", title="3.9  (М↔Ч, К↔Ц, Д↔З)")
    grid_rows(img, d, 90, 1170, ["- Я К П Г З", "Є И В Т С М", "- Ж Й Д Б Ч"], ["Ц Л У І Щ Ї", "Х Н О А Е Ю", "Ш Р , . Ь Ф"], changed="РМЦГЙК", title="4.0  (Р↔М, Ц↔Г, Й↔К) — рекомендована")
    f = font(30)
    for i, line in enumerate(["Пари одним пальцем:", "3.8 — 2,91 %", "3.9 — 1,96 %", "4.0 — 1,84 %", "", "Бічні розтяжки:", "3.8 — 4,59 %", "3.9 — 4,62 %", "4.0 — 1,24 %", "", "«Ножиці»:", "3.8 — 0,76 %", "3.9 — 1,41 %", "4.0 — 0,93 %"]):
        d.text((1560, 330 + i * 46), line, font=font(30, i in (0, 5, 10)), fill=INK)
    pages.append(("7-versions", img))

    img, d = page("Евеліна 4.0 — звичайна клавіатура", "Системна розкладка (Windows / Linux / macOS). Ті самі літери під тими самими пальцями. AltGr: Г→Ґ, «,»→«, «.»→», «-»→—")
    rows = [("' 1 2 3 4 5 6 7 8 9 0 - =", 0.0), ("Я К П Г З Ц Л У І Щ Ї Є", 1.5), ("И В Т С М Х Н О А Е Ю", 1.75), ("Ж Й Д Б Ч Ш Р , . Ь", 2.25)]
    k, g = 132, 12
    shift = {"'": "₴", "1": "!", "2": '"', "3": "№", "4": ";", "5": "%", "6": ":", "7": "?", "8": "*", "9": "(", "0": ")", "-": "_", "=": "+", ",": ";", ".": ":"}
    for r, (row, off) in enumerate(rows):
        y = 330 + r * (k + g)
        if r:
            names = {1: "Tab", 2: "Caps", 3: "Shift"}[r]
            d.rounded_rectangle([90, y, 90 + int(off * (k + g)) - g, y + k], radius=14, fill=EXTRA, outline=LINE, width=3)
            d.text((104, y + 44), names, font=font(30), fill=DIM)
        for c, ch in enumerate(row.split()):
            x = 90 + int((off + c) * (k + g))
            fill = HOME if r == 2 and ch in "ИВТСНОАЕ" else "white"
            d.rounded_rectangle([x, y, x + k, y + k], radius=14, fill=fill, outline=LINE, width=3)
            f = font(54, True)
            d.text((x + (k - d.textlength(ch, font=f)) / 2, y + 40), ch, font=f, fill=INK)
            if ch in shift:
                d.text((x + 12, y + 6), shift[ch], font=font(30), fill=DIM)
        if r == 1:
            x = 90 + int((off + 12) * (k + g))
            d.rounded_rectangle([x, y, x + int(1.5 * k), y + k], radius=14, fill="white", outline=LINE, width=3)
            d.text((x + 70, y + 40), "Ф", font=font(54, True), fill=INK)
            d.text((x + 12, y + 6), "\\", font=font(30), fill=DIM)
    d.text((90, 330 + 4 * (k + g) + 30), "Ліва рука: мізинець Я И Ж  ·  безіменний К В Й  ·  середній П Т Д  ·  вказівний Г З С М Б Ч", font=font(30), fill=INK)
    d.text((90, 330 + 4 * (k + g) + 80), "Права рука: вказівний Ц Л Х Н Ш Р  ·  середній У О ,  ·  безіменний І А .  ·  мізинець Щ Е Ь Ї Ю Є Ф", font=font(30), fill=INK)
    d.text((90, 330 + 4 * (k + g) + 150), "Апостроф — клавіша ліворуч від 1 (як у звичайній українській). Комбо тут немає: розділові знаки — цифровий ряд із Shift.", font=font(28), fill=INK)
    pages.append(("8-regular-keyboard", img))

    out = os.path.join(ROOT, "print")
    os.makedirs(out, exist_ok=True)
    for name, im in pages:
        im.save(os.path.join(out, name + ".png"), dpi=(200, 200))
    imgs = [im for _, im in pages]
    imgs[0].save(os.path.join(out, "evelina-4.0-print.pdf"), save_all=True, append_images=imgs[1:], resolution=200.0)
    print(len(pages), "pages ->", out)


if __name__ == "__main__":
    main()
