# Evelina: I measured a Ukrainian keyboard layout, and the standard one lost tenfold

🇺🇦 [Українська версія](story.uk.md) · [Repository](https://github.com/vasyl-tihai/eva-keyboard-layout-ua)

There are plenty of optimized layouts for English and almost none for Ukrainian. The standard layout, ЙЦУКЕН, is a typewriter design: nobody shaped it for ten-finger touch typing, let alone for a 42-key split board. When I moved to a Corne that became obvious at once — the index fingers run all over the board while the rest idle.

So I stopped trusting feelings and started counting. The result is two layouts, an analyzer and an optimizer.

## What is wrong with ЙЦУКЕН

The corpus is 6.2 M letters across three genres: balanced written text (Brown-UK), conversational (subtitles) and Wikipedia. On it ЙЦУКЕН shows:

- **The two index fingers do 59.6 % of all keystrokes.**
- **18.3 % of bigrams are typed with one finger.** «ро», «но», «то», «го», «ка» are the most frequent pairs of the language, and each makes a finger jump between keys.
- Only 44 % of typing lands on the home row.

## Two approaches

**Evelina** is designed by hand: consonants mostly on the left, the main vowels on the right, the most frequent letters on the home row. From 3.0 to 4.0 I moved letters and watched the numbers.

**Lina** is the same task given to simulated annealing: swap letters hundreds of thousands of times, "type" the corpus, keep the minimum.

```text
Evelina 4.0
[   ] [ Я ] [ К ] [ П ] [ Г ] [ З ]        [ Ц ] [ Л ] [ У ] [ І ] [ Щ ] [ Ї ]
[ Є ] [ И ] [ В ] [ Т ] [ С ] [ М ]        [ Х ] [ Н ] [ О ] [ А ] [ Е ] [ Ю ]
[   ] [ Ж ] [ Й ] [ Д ] [ Б ] [ Ч ]        [ Ш ] [ Р ] [ , ] [ . ] [ Ь ] [ Ф ]
```

## The numbers

| Layout | SFB | Lateral stretches | Home row | Pinkies |
|---|---|---|---|---|
| ЙЦУКЕН | 18.29 % | 4.04 % | 43.9 % | 9.4 % |
| Evelina 3.9 | 1.96 % | 4.62 % | 58.3 % | 20.0 % |
| **Evelina 4.0** | **1.84 %** | **1.24 %** | 57.1 % | 20.0 % |
| Lina 2.0 | 0.52 % | 0.56 % | 50.1 % | 12.6 % |

## Three things I did not expect

**1. One bug in the model costs the whole layout.** The first optimizer treated the inner column as a separate "finger". In reality it is the same index finger. That is how the old Lina got lovely hand alternation and a 24.5 % pinky load. With the model fixed the pinkies carry 12.6 %.

**2. Optimize on what you actually type.** A Lina generated on Wikipedia alone got three times worse on conversational text: 0.48 % against 1.66 % SFB. A heavily inflected language shifts its bigrams a lot between genres.

**3. A single metric lies.** Version 3.9 cut SFB by a third and I thought it was nearly final. Then I added more metrics to the analyzer. Scissors had doubled: in the very common word «як», Я sat on the top-row pinky and К on the bottom-row ring finger. And lateral stretches were 4.6 %, because Р lived on the inner column next to П and Т.

Version 4.0 grew out of that. An exhaustive search over sets of three swaps found Р↔М, Ц↔Г, Й↔К: lateral stretches fell from 4.62 % to 1.24 %, scissors from 1.41 % to 0.93 %.

## The honest price

- Pinkies carry 20 % (И and Е live there), and no small set of swaps fixes it.
- 13.5 % of trigrams are one-hand redirects — the cost of keeping all vowels on one side.
- In 4.0 Р left the home row and sits under Н, so «рн» is now a same-finger pair (0.15 %).

4.0 is brand new: its numbers are measured, the long typing mileage is not there yet. The previous 3.9 stays in the repository for those who want the proven one.

## You do not need a split keyboard to try it

Six formats: a **Vial** file, **QMK** and **ZMK** keymaps for a standard 42-key Corne (built in CI), and OS layouts for **Windows, Linux and macOS** on a regular keyboard.

## What I am asking for

- Try it and tell me what feels wrong — concrete words your fingers trip on are the most useful.
- If you have a Mac, please test the `.keylayout` file: it is generated and has never met a real Mac.
- Run the analyzer on your own texts and compare with my numbers. Feedback on the metric model (inner column counted as the index finger, n-grams counted inside words only) is very welcome.

Write in [Discussions](https://github.com/vasyl-tihai/eva-keyboard-layout-ua/discussions) or open an issue. MIT license.
