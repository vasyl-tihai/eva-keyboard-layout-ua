# -*- coding: utf-8 -*-
"""
Аналізатор клавіатурних розкладок для української мови.

Рахує метрики спільноти ергономічних розкладок:
  - SFB%        — біграми одним пальцем (Same Finger Bigrams), менше = краще
  - SFS%        — той самий палець через одну літеру (Same Finger Skipgrams)
  - LSB%        — бічні розтяжки: вказівний у внутрішній колонці + середній тієї ж руки
  - Scissors%   — «ножиці»: сусідні пальці однієї руки, верхній ряд проти нижнього
  - Redirects%  — триграми однією рукою зі зміною напрямку
  - Alternation — чергування рук; Rolls — перекати на одній руці (inward/outward)
  - Домашній ряд, мізинці, внутрішня колонка, навантаження на кожен палець
  - Топ найгірших SFB-біграм для кожної розкладки

Використання:
    python analyzer.py шлях/до/корпусу.txt [ще_файли.txt ...]
    python tools/fetch_corpus.py        # завантажити корпус, на якому пораховано README

Пробіл та апостроф розривають n-грами: між словами реальний набір іде
через клавішу Space, тож міжслівні пари літер не є ані SFB, ані перекатом.
"""
import sys
import re
from collections import Counter

LETTERS = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"

# ---------------------------------------------------------------
# Опис розкладок: літера -> (рука, палець, ряд, внутрішня_колонка)
# рука: 'L'/'R'; палець: 0=мізинець, 1=безіменний, 2=середній, 3=вказівний
# (внутрішня колонка — це ТОЙ САМИЙ вказівний палець, а не окремий);
# ряд: 0=верхній, 1=домашній, 2=нижній
# ---------------------------------------------------------------

def grid(rows_left, rows_right, fingers_left, fingers_right):
    """Будує мапу з текстових рядків розкладки. '-' = порожньо."""
    m = {}
    inner_left = len(fingers_left) - 1   # остання колонка лівої руки
    for r, row in enumerate(rows_left):
        for c, ch in enumerate(row.split()):
            if ch != "-":
                m[ch] = ("L", fingers_left[c], r, c == inner_left)
    for r, row in enumerate(rows_right):
        for c, ch in enumerate(row.split()):
            if ch != "-":
                m[ch] = ("R", fingers_right[c], r, c == 0)
    return m

LAYOUTS = {}

# ЙЦУКЕН (стандартна українська, класична постановка пальців)
LAYOUTS["ЙЦУКЕН"] = grid(
    ["й ц у к е", "ф і в а п", "я ч с м и"],
    ["н г ш щ з х ї", "р о л д ж є -", "т ь б ю - - -"],
    [0, 1, 2, 3, 3],
    [3, 3, 2, 1, 0, 0, 0],
)
LAYOUTS["ЙЦУКЕН"]["ґ"] = LAYOUTS["ЙЦУКЕН"]["г"]  # AltGr+г

# Евеліна 3.8 (README, 6 колонок на половину)
LAYOUTS["Евеліна 3.8"] = grid(
    ["- я й п к д", "є и в т с р", "- ж ц з б м"],
    ["г л у і щ ї", "х н о а е ю", "ш ч - - ь ф"],
    [0, 0, 1, 2, 3, 3],
    [3, 3, 2, 1, 0, 0],
)
LAYOUTS["Евеліна 3.8"]["ґ"] = LAYOUTS["Евеліна 3.8"]["г"]  # комбо Г+Л, рахуємо на пальці Г

# Евеліна 3.9 (рекомендована: обміни М<->Ч, К<->Ц, Д<->З відносно 3.8)
LAYOUTS["Евеліна 3.9"] = grid(
    ["- я й п ц з", "є и в т с р", "- ж к д б ч"],
    ["г л у і щ ї", "х н о а е ю", "ш м - - ь ф"],
    [0, 0, 1, 2, 3, 3],
    [3, 3, 2, 1, 0, 0],
)
LAYOUTS["Евеліна 3.9"]["ґ"] = LAYOUTS["Евеліна 3.9"]["г"]  # комбо Г+Л, рахуємо на пальці Г

# Евеліна 3.9+ (експериментальна, PROPOSALS.md)
LAYOUTS["Евеліна 3.9+"] = grid(
    ["- я р п к д", "є и в т с г", "- ж ц з б ч"],
    ["й л а і щ ї", "х н о е у ю", "ш м - - ь ф"],
    [0, 0, 1, 2, 3, 3],
    [3, 3, 2, 1, 0, 0],
)
LAYOUTS["Евеліна 3.9+"]["ґ"] = LAYOUTS["Евеліна 3.9+"]["г"]

# Евеліна 4.0 — кандидат (обміни Р<->М, Ц<->Г, Й<->К відносно 3.9), файл Eva-4.0.vil
LAYOUTS["Евеліна 4.0 (канд.)"] = grid(
    ["- я к п г з", "є и в т с м", "- ж й д б ч"],
    ["ц л у і щ ї", "х н о а е ю", "ш р - - ь ф"],
    [0, 0, 1, 2, 3, 3],
    [3, 3, 2, 1, 0, 0],
)
LAYOUTS["Евеліна 4.0 (канд.)"]["ґ"] = LAYOUTS["Евеліна 4.0 (канд.)"]["г"]  # комбо Г+З

# Ліна (10 000 000 ітерацій, README)
LAYOUTS["Ліна 10М"] = grid(
    ["е я ґ з ю", "і а о т ї", "ь и у ж ш"],
    ["є г м с ф ц", "й к н р в д", "х п л ч б щ"],
    [0, 1, 2, 3, 3],
    [3, 3, 2, 1, 0, 0],
)

# Ліна 2.0 (перегенерована чесною моделлю, PROPOSALS.md)
LAYOUTS["Ліна 2.0"] = grid(
    ["ю з л д ц", "к с н т б", "ї ч є м щ"],
    ["ь е а р г ф", "у и о в п х", "ґ і я й ш ж"],
    [0, 1, 2, 3, 3],
    [3, 3, 2, 1, 0, 0],
)

# Canary Phonetic UA (5 колонок + ь на зовнішній правій)
LAYOUTS["Canary Phonetic UA"] = grid(
    ["ш л и п к", "ц р с т б", "я й в д г"],
    ["з ф о у ь", "м н е і а", "х ж ч ю щ"],
    [0, 1, 2, 3, 3],
    [3, 3, 2, 1, 0, 0],
)
for extra, base in (("є", "е"), ("ї", "і"), ("ґ", "г")):  # tap-hold
    LAYOUTS["Canary Phonetic UA"][extra] = LAYOUTS["Canary Phonetic UA"][base]


# ---------------------------------------------------------------
# Корпус: частоти літер та внутрішньослівних n-грам
# ---------------------------------------------------------------

def load_corpus(paths):
    word_re = re.compile(f"[{LETTERS}]+")
    chars = Counter()
    bigrams = Counter()
    skipgrams = Counter()   # літери через одну: (w[i], w[i+2])
    trigrams = Counter()
    for path in paths:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                # апостроф і будь-який не-літерний символ розривають слово
                for word in word_re.findall(line.lower()):
                    chars.update(word)
                    bigrams.update(zip(word, word[1:]))
                    skipgrams.update(zip(word, word[2:]))
                    trigrams.update(zip(word, word[1:], word[2:]))
    return chars, bigrams, skipgrams, trigrams


# ---------------------------------------------------------------
# Метрики
# ---------------------------------------------------------------

def analyze(layout, chars, bigrams, skipgrams=None, trigrams=None):
    total_chars = sum(chars[c] for c in chars if c in layout)
    total_bi = 0
    sfb = alt = roll_in = roll_out = lsb = scissors = 0
    sfb_top = Counter()
    for (a, b), n in bigrams.items():
        if a not in layout or b not in layout:
            continue
        total_bi += n
        ha, fa, ra, ia = layout[a]
        hb, fb, rb, ib = layout[b]
        if ha != hb:
            alt += n
            continue
        if fa == fb:
            if a != b:  # повтор тієї самої літери не рахуємо як SFB
                sfb += n
                sfb_top[a + b] += n
            continue
        if fb > fa:  # до вказівного = inward
            roll_in += n
        else:
            roll_out += n
        # бічна розтяжка: вказівний у внутрішній колонці + середній палець
        if (ia and fb == 2) or (ib and fa == 2):
            lsb += n
        # ножиці: сусідні пальці, верхній ряд проти нижнього
        if abs(fa - fb) == 1 and abs(ra - rb) == 2:
            scissors += n

    total_skip = sfs = 0
    for (a, b), n in (skipgrams or {}).items():
        if a not in layout or b not in layout:
            continue
        total_skip += n
        if a != b and layout[a][:2] == layout[b][:2]:
            sfs += n

    total_tri = redirects = 0
    for (a, b, c), n in (trigrams or {}).items():
        if a not in layout or b not in layout or c not in layout:
            continue
        total_tri += n
        (ha, fa, _, _), (hb, fb, _, _), (hc, fc, _, _) = layout[a], layout[b], layout[c]
        if ha == hb == hc and fa != fb and fb != fc and (fa < fb) != (fb < fc):
            redirects += n

    hand_l = sum(n for c, n in chars.items() if c in layout and layout[c][0] == "L")
    fingers = Counter()
    home = inner = 0
    for c, n in chars.items():
        if c not in layout:
            continue
        hand, fin, row, is_inner = layout[c]
        fingers[(hand, fin)] += n
        if row == 1:
            home += n
        if is_inner:
            inner += n

    pct = lambda x, t: 100.0 * x / t if t else 0.0
    return {
        "sfb": pct(sfb, total_bi),
        "sfs": pct(sfs, total_skip),
        "lsb": pct(lsb, total_bi),
        "scissors": pct(scissors, total_bi),
        "redirects": pct(redirects, total_tri),
        "alt": pct(alt, total_bi),
        "roll_in": pct(roll_in, total_bi),
        "roll_out": pct(roll_out, total_bi),
        "hand_l": pct(hand_l, total_chars),
        "home": pct(home, total_chars),
        "inner": pct(inner, total_chars),
        "pinky": pct(fingers[("L", 0)] + fingers[("R", 0)], total_chars),
        "fingers": {k: pct(v, total_chars) for k, v in fingers.items()},
        "sfb_top": sfb_top.most_common(10),
        "sfb_top_pct": [(bg, pct(n, total_bi)) for bg, n in sfb_top.most_common(10)],
    }


def main():
    paths = sys.argv[1:]
    if not paths:
        print(__doc__)
        sys.exit(1)
    chars, bigrams, skipgrams, trigrams = load_corpus(paths)
    total = sum(chars.values())
    print(f"Корпус: {total:,} літер, {sum(bigrams.values()):,} біграм\n")

    results = {name: analyze(lay, chars, bigrams, skipgrams, trigrams)
               for name, lay in LAYOUTS.items()}

    header = f"{'Розкладка':<20} {'SFB%':>6} {'Черг.%':>7} {'Rolls in%':>9} {'Rolls out%':>10} {'Дім.ряд%':>9} {'Мізинці%':>9} {'Ліва%':>6}"
    print(header)
    print("-" * len(header))
    for name, r in results.items():
        print(f"{name:<20} {r['sfb']:>6.2f} {r['alt']:>7.1f} {r['roll_in']:>9.1f} "
              f"{r['roll_out']:>10.1f} {r['home']:>9.1f} {r['pinky']:>9.1f} {r['hand_l']:>6.1f}")

    print()
    header = f"{'Розкладка':<20} {'SFS%':>6} {'LSB%':>6} {'Ножиці%':>8} {'Редиректи%':>11} {'Внутр.кол.%':>12}"
    print(header)
    print("-" * len(header))
    for name, r in results.items():
        print(f"{name:<20} {r['sfs']:>6.2f} {r['lsb']:>6.2f} {r['scissors']:>8.2f} "
              f"{r['redirects']:>11.2f} {r['inner']:>12.1f}")

    print()
    header = (f"{'Навантаження, %':<20} " + " ".join(f"{h:>5}" for h in
              ("Л.міз", "Л.без", "Л.сер", "Л.вк", "П.вк", "П.сер", "П.без", "П.міз")))
    print(header)
    print("-" * len(header))
    order = [("L", 0), ("L", 1), ("L", 2), ("L", 3), ("R", 3), ("R", 2), ("R", 1), ("R", 0)]
    for name, r in results.items():
        print(f"{name:<20} " + " ".join(f"{r['fingers'].get(k, 0.0):>5.1f}" for k in order))

    print()
    for name, r in results.items():
        top = ", ".join(f"{bg} {p:.3f}%" for bg, p in r["sfb_top_pct"][:8])
        print(f"Топ SFB [{name}]: {top}")


if __name__ == "__main__":
    main()
