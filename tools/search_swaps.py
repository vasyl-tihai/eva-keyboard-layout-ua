# -*- coding: utf-8 -*-
"""
Пошук покращень Евеліни малою кількістю обмінів (щоб не перевчатись з нуля).

Від базової розкладки перебирає всі набори з 1, 2 і 3 обмінів літер і показує
найкращі за зваженою оцінкою, а також «стелю» — вільну оптимізацію тієї самої
геометрії (скільки взагалі можна виграти, якщо переставити все).

    python tools/search_swaps.py corpus_texts/brown.txt corpus_texts/subs.txt corpus_texts/wiki.txt

Оцінка (менше = краще), усе у відсотках:
    SFB + 0.25*SFS + 0.5*LSB + 0.5*ножиці + 2.0*(середнє зусилля на натискання)
Коми, крапки й порожні клавіші не рухаються.
"""
import itertools
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import analyzer  # noqa: E402

BASE_NAME = "Евеліна 3.9"
LEFT = ["- я й п ц з", "є и в т с р", "- ж к д б ч"]
RIGHT = ["г л у і щ ї", "х н о а е ю", "ш м - - ь ф"]
FINGERS_L = [0, 0, 1, 2, 3, 3]
FINGERS_R = [3, 3, 2, 1, 0, 0]
# Зусилля клавіші 1..10: колонки від зовнішньої (мізинець) до внутрішньої, ряди верх/дім/низ
EFFORT = [[10, 8, 10], [8, 5, 10], [4, 3, 6], [2, 1, 5], [3, 1, 4], [7, 6, 8]]
W_SFS, W_LSB, W_SCISSORS, W_EFFORT = 0.25, 0.5, 0.5, 2.0

# ---- слоти: (рука, палець, ряд, внутрішня, зусилля) -------------------------
SLOTS, BASE = [], []
for r in range(3):
    for c, ch in enumerate(LEFT[r].split()):
        if ch != "-":
            SLOTS.append(("L", FINGERS_L[c], r, c == 5, EFFORT[c][r]))
            BASE.append(ch)
    for c, ch in enumerate(RIGHT[r].split()):
        if ch != "-":
            SLOTS.append(("R", FINGERS_R[c], r, c == 0, EFFORT[5 - c][r]))
            BASE.append(ch)
N = len(SLOTS)


def pair_weights(s, t):
    """(штраф за біграму, штраф за скіпграму) для пари слотів."""
    if s == t:
        return 0.0, 0.0
    (hs, fs, rs, ins, _), (ht, ft, rt, int_, _) = SLOTS[s], SLOTS[t]
    if hs != ht:
        return 0.0, 0.0
    if fs == ft:
        return 1.0, W_SFS
    cost = 0.0
    if (ins and ft == 2) or (int_ and fs == 2):
        cost += W_LSB
    if abs(fs - ft) == 1 and abs(rs - rt) == 2:
        cost += W_SCISSORS
    return cost, 0.0


PB = [[pair_weights(s, t)[0] for t in range(N)] for s in range(N)]
PS = [[pair_weights(s, t)[1] for t in range(N)] for s in range(N)]
EFF = [s[4] for s in SLOTS]


def build_tables(paths):
    chars, bigrams, skipgrams, _ = analyzer.load_corpus(paths)
    idx = {ch: i for i, ch in enumerate(BASE)}
    tc = sum(n for c, n in chars.items() if c in idx)
    tb = sum(n for (a, b), n in bigrams.items() if a in idx and b in idx)
    ts = sum(n for (a, b), n in skipgrams.items() if a in idx and b in idx)
    U = [100.0 * chars[c] / tc for c in BASE]
    B = [[0.0] * N for _ in range(N)]
    S = [[0.0] * N for _ in range(N)]
    for (a, b), n in bigrams.items():
        if a in idx and b in idx:
            B[idx[a]][idx[b]] = 100.0 * n / tb
    for (a, b), n in skipgrams.items():
        if a in idx and b in idx:
            S[idx[a]][idx[b]] = 100.0 * n / ts
    # розріджені списки: рахуємо лише ненульові пари
    pairs = [(a, b, B[a][b], S[a][b]) for a in range(N) for b in range(N) if B[a][b] or S[a][b]]
    return (chars, bigrams, skipgrams), U, pairs


def score(pos, U, pairs):
    """pos[i] = слот літери BASE[i]."""
    total = W_EFFORT * sum(U[i] * EFF[pos[i]] for i in range(N)) / 100.0
    for a, b, nb, ns in pairs:
        pa, pb = pos[a], pos[b]
        total += nb * PB[pa][pb] + ns * PS[pa][pb]
    return total


def to_layout(pos):
    lay = {BASE[i]: SLOTS[pos[i]][:4] for i in range(N)}
    lay["ґ"] = lay["г"]
    return lay


def rows(pos):
    by_slot = {pos[i]: BASE[i] for i in range(N)}
    it = iter(range(N))
    out = []
    for r in range(3):
        def side(row):
            return " ".join(f"[ {by_slot[next(it)].upper()} ]" if ch != "-" else
                            ("[ , ]" if "ш" in RIGHT[2] and row is RIGHT[2] and i == 2 else
                             "[ . ]" if row is RIGHT[2] and i == 3 else "[   ]")
                            for i, ch in enumerate(row.split()))
        out.append(side(LEFT[r]) + "        " + side(RIGHT[r]))
    return "\n".join(out)


def describe(label, pos, corpus, U, pairs):
    chars, bigrams, skipgrams = corpus
    m = analyzer.analyze(to_layout(pos), chars, bigrams, skipgrams)
    moved = sum(1 for i in range(N) if pos[i] != i)
    print(f"{label:<34} оцінка {score(pos, U, pairs):6.3f} | SFB {m['sfb']:.2f} SFS {m['sfs']:.2f} "
          f"LSB {m['lsb']:.2f} ножиці {m['scissors']:.2f} | дім.ряд {m['home']:.1f} "
          f"мізинці {m['pinky']:.1f} внутр. {m['inner']:.1f} | літер переставлено {moved}")


def swap_name(x, y):
    return f"{BASE[x].upper()}↔{BASE[y].upper()}"


def main():
    paths = sys.argv[1:]
    if not paths:
        sys.exit(__doc__)
    corpus, U, pairs = build_tables(paths)
    base = list(range(N))
    all_swaps = list(itertools.combinations(range(N), 2))

    def apply(pos, swaps):
        pos = pos[:]
        for x, y in swaps:
            pos[x], pos[y] = pos[y], pos[x]
        return pos

    print(f"База: {BASE_NAME}\n")
    describe("0 обмінів (база)", base, corpus, U, pairs)

    one = sorted((score(apply(base, [s]), U, pairs), [s]) for s in all_swaps)
    print("\nНайкращі одиночні обміни:")
    for sc, sw in one[:8]:
        describe("  " + ", ".join(swap_name(*s) for s in sw), apply(base, sw), corpus, U, pairs)

    beam = one[:40]
    for k in (2, 3, 4):
        seen, nxt = set(), []
        for _, sw in beam:
            cur = apply(base, sw)
            for s in all_swaps:
                pos = apply(cur, [s])
                key = tuple(pos)
                if key in seen:
                    continue
                seen.add(key)
                nxt.append((score(pos, U, pairs), sw + [s]))
        nxt.sort(key=lambda t: t[0])
        beam = nxt[:40]
        print(f"\nНайкращі набори з {k} обмінів:")
        for sc, sw in beam[:5]:
            describe("  " + ", ".join(swap_name(*s) for s in sw), apply(base, sw), corpus, U, pairs)
        if k == 3:
            best3 = apply(base, beam[0][1])

    # стеля: вільний відпал на тій самій геометрії
    rng = random.Random(42)
    best_pos, best_sc = None, float("inf")
    for _ in range(3):
        pos = base[:]
        rng.shuffle(pos)
        cur = score(pos, U, pairs)
        iters, t0 = 40_000, 0.5
        for i in range(iters):
            temp = t0 * (0.001 / t0) ** (i / iters)
            x, y = rng.sample(range(N), 2)
            pos[x], pos[y] = pos[y], pos[x]
            new = score(pos, U, pairs)
            if new < cur or rng.random() < math.exp((cur - new) / temp):
                cur = new
                if cur < best_sc:
                    best_sc, best_pos = cur, pos[:]
            else:
                pos[x], pos[y] = pos[y], pos[x]
    print("\nСтеля геометрії (вільна оптимізація, усе переставлено):")
    describe("  вільний відпал", best_pos, corpus, U, pairs)
    print(rows(best_pos))
    print("\nНайкращий набір із 3 обмінів:")
    print(rows(best3))


if __name__ == "__main__":
    main()
