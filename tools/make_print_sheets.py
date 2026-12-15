# -*- coding: utf-8 -*-
"""
Аркуші для друку (A4, альбомна): шари Eva-4.0.vil, комбо, версії Евеліни, варіант
для звичайної клавіатури. Результат: print/evelina-4.0-print.pdf і print/*.png.
Потрібен Pillow і шрифти Segoe UI (Windows).
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 2339, 1654            # A4 альбомна, 200 dpi
K, G = 150, 14               # клавіша й проміжок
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


def key(d, x, y, text, fill="white", sub=None, w=K):
    d.rounded_rectangle([x, y, x + w, y + K], radius=18, fill=fill, outline=LINE, width=3)
    if text:
        size = 62 if len(text) <= 2 else 36 if len(text) <= 5 else 28
        f = font(size, True)
        tw = d.textlength(text, font=f)
        d.text((x + (w - tw) / 2, y + (K - size) / 2 - 10), text, font=f, fill=INK)
    if sub:
        f = font(22)
        d.text((x + 10, y + K - 34), sub, font=f, fill=DIM)


def page(title, subtitle):
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((90, 60), title, font=font(64, True), fill=INK)
    d.text((90, 150), subtitle, font=font(32), fill=DIM)
    d.text((W - 90, H - 70), "github.com/vasyl-tihai/eva-keyboard-layout-ua", font=font(24), fill=DIM, anchor="ra")
    return img, d


def split_board(d, layer, mode, top=330, changed=(), rowgap=0):
    """Малює шар із .vil: 3 ряди 6+6 (права зовнішня колонка — з 4-го ряду матриці),
    великі пальці й додаткові клавіші окремо."""
    step = K + G
    vstep = step + rowgap
    left_x, right_x = 90, 90 + 6 * step + 180
    for r in range(3):
        for c in range(6):
            t = label(layer[r][c], mode)
            fill = CHG if t in changed else HOME if r == 1 else "white"
            key(d, left_x + c * step, top + r * vstep, t, fill)
        right = layer[r][7:12] + [layer[3][9 + r]]
        for c, code in enumerate(right):
            t = label(code, mode)
            fill = CHG if t in changed else HOME if r == 1 else "white"
            key(d, right_x + c * step, top + r * vstep, t, fill)
    ty = top + 3 * vstep + 40
    for i, code in enumerate(layer[3][3:6]):
        key(d, left_x + (3 + i) * step, ty, label(code, mode), EXTRA)
    for i, code in enumerate(layer[3][6:9]):
        key(d, right_x + i * step, ty, label(code, mode), EXTRA)
    d.text((left_x, ty + K + 50), "Додаткові клавіші плати:", font=font(28), fill=DIM)
    extras = [layer[0][6], layer[1][6], layer[3][0], layer[3][1]]
    notes = ["центр 1", "центр 2", "дод. 1", "дод. 2"]
    for i, (code, note) in enumerate(zip(extras, notes)):
        key(d, left_x + 420 + i * (K + 40), ty + K + 20, label(code, mode), EXTRA, sub=note)
    return left_x, right_x, step


def grid_rows(d, x, y, left, right, scale=0.62, changed=(), title=None):
    k, g = int(K * scale), int(G * scale)
    if title:
        d.text((x, y - 58), title, font=font(36, True), fill=INK)
    for r in range(3):
        for side, row, x0 in ((0, left[r], x), (1, right[r], x + 6 * (k + g) + 70)):
            for c, ch in enumerate(row.split()):
                if ch == "-":
                    continue
                fill = CHG if ch in changed else HOME if r == 1 else "white"
                X, Y = x0 + c * (k + g), y + r * (k + g)
                d.rounded_rectangle([X, Y, X + k, Y + k], radius=12, fill=fill, outline=LINE, width=2)
                f = font(44, True)
                d.text((X + (k - d.textlength(ch, font=f)) / 2, Y + 14), ch, font=f, fill=INK)


def main():
    vil = json.load(open(os.path.join(ROOT, "Eva-4.0.vil"), encoding="utf-8"))
    L = vil["layout"]
    pages = []

    img, d = page("Евеліна 4.0 — шар 0: українська", "Основний шар. Синім — домашній ряд. ОС має стояти на українській розкладці.")
    lx, rx, step = split_board(d, L[0], "ua")
    pages.append(("1-layer0-ua", img))

    img, d = page("Евеліна 4.0 — комбо (шар 0)", "Дві клавіші разом. Червона дужка з'єднує пару, на ній — результат. У+І тримати: шар цифр під лівою рукою.")
    RG = 90
    lx, rx, step = split_board(d, L[0], "ua", rowgap=RG)
    pos = {}
    for r in range(3):
        y = 330 + r * (step + RG)
        for c in range(6):
            pos[label(L[0][r][c], "ua")] = (lx + c * step, y, c)
        for c, code in enumerate(L[0][r][7:12] + [L[0][3][9 + r]]):
            pos[label(code, "ua")] = (rx + c * step, y, c)
    out_names = {"KC_GRAVE": "'", "KC_MINUS": "-", "KC_NONUS_BSLASH": "Ґ", "LSFT(KC_BSLASH)": "/", "MO(2)": "цифри"}
    RED = "#c0392b"
    for cb in vil["combo"]:
        if cb[0] == "KC_NO":
            continue
        a, b = sorted((pos[label(cb[0], "ua")], pos[label(cb[1], "ua")]))
        res = out_names.get(cb[4]) or label(cb[4], "ua")
        far = abs(a[2] - b[2]) > 1                 # пара через клавішу — дужка нижче
        y = a[1] + K + (58 if far else 22)
        x1, x2 = a[0] + K / 2, b[0] + K / 2
        d.line([x1, y, x2, y], fill=RED, width=6)
        for x in (x1, x2):
            d.line([x, a[1] + K + 4, x, y], fill=RED, width=6)
        f = font(34, True)
        tw = d.textlength(res, font=f)
        mx = (x1 + x2) / 2
        d.rounded_rectangle([mx - tw / 2 - 12, y - 24, mx + tw / 2 + 12, y + 24], radius=10, fill=RED)
        d.text((mx - tw / 2, y - 27), res, font=f, fill="white")
    pages.append(("2-combos", img))

    img, d = page("Евеліна 4.0 — шар 1: англійська (Canary)", "Вмикається макросом ENG зі службового шару (Ctrl+1 + шар 1).")
    split_board(d, L[1], "en")
    pages.append(("3-layer1-en", img))

    img, d = page("Евеліна 4.0 — шар 2: цифри й символи", "Тримати У+І (комбо) або «→ шар 2» зі службового. Порожні клавіші — як на шарі 0. З Shift: ! \" № ; % : ? * ( )")
    split_board(d, L[2], "ua")
    pages.append(("4-layer2-digits", img))

    img, d = page("Евеліна 4.0 — шар 7: службовий", "Вхід — клавіша «→ шар 7» під лівим великим пальцем. УКР / ENG перемикають мову й шар.")
    split_board(d, L[7], "ua")
    pages.append(("5-layer7-service", img))

    img, d = page("Евеліна 4.0 — шар 3", "Додатковий шар із твого файла (вхід зі службового шару).")
    split_board(d, L[3], "en")
    pages.append(("6-layer3", img))

    img, d = page("Версії Евеліни", "Помаранчевим — клавіші, змінені відносно попередньої версії. Синім — домашній ряд.")
    grid_rows(d, 90, 320, ["- Я Й П К Д", "Є И В Т С Р", "- Ж Ц З Б М"], ["Г Л У І Щ Ї", "Х Н О А Е Ю", "Ш Ч , . Ь Ф"], title="3.8")
    grid_rows(d, 90, 760, ["- Я Й П Ц З", "Є И В Т С Р", "- Ж К Д Б Ч"], ["Г Л У І Щ Ї", "Х Н О А Е Ю", "Ш М , . Ь Ф"], changed="МЧКЦДЗ", title="3.9  (М↔Ч, К↔Ц, Д↔З)")
    grid_rows(d, 90, 1200, ["- Я К П Г З", "Є И В Т С М", "- Ж Й Д Б Ч"], ["Ц Л У І Щ Ї", "Х Н О А Е Ю", "Ш Р , . Ь Ф"], changed="РМЦГЙК", title="4.0  (Р↔М, Ц↔Г, Й↔К) — рекомендована")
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
