# -*- coding: utf-8 -*-
"""
Збирає мішаний український корпус для analyzer.py / main.py (три жанри):

  brown.txt — збалансована письмова мова (Brown-UK, git clone)
  subs.txt  — розмовна (OpenSubtitles v2018, перші N МБ потоку)
  wiki.txt  — енциклопедична (випадкові статті української Вікіпедії)

Використання:
    python tools/fetch_corpus.py --out corpus_texts
    python analyzer.py corpus_texts/brown.txt corpus_texts/subs.txt corpus_texts/wiki.txt

Залежностей немає (потрібен лише git у PATH). Обсяги — у літерах.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import zlib

LETTERS = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"
LETTER_RE = re.compile(f"[{LETTERS}]", re.I)
UA = {"User-Agent": "keyboard-layout-corpus-fetch/1.0"}
SUBS_URL = "https://object.pouta.csc.fi/OPUS-OpenSubtitles/v2018/mono/uk.txt.gz"
WIKI_API = "https://uk.wikipedia.org/w/api.php"


def count_letters(text):
    return len(LETTER_RE.findall(text))


def fetch_brown(path, limit):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["git", "clone", "--depth", "1", "-q",
                        "https://github.com/brown-uk/corpus", tmp], check=True)
        total = 0
        with open(path, "w", encoding="utf-8") as out:
            root = os.path.join(tmp, "data", "good")
            for name in sorted(os.listdir(root)):
                if not name.endswith(".txt"):
                    continue
                with open(os.path.join(root, name), encoding="utf-8", errors="ignore") as f:
                    text = f.read()
                m = re.search(r"<body>(.*?)</body>", text, re.S)
                body = re.sub(r"<[^>]+>", " ", m.group(1) if m else text)
                out.write(body + "\n")
                total += count_letters(body)
                if total >= limit:
                    break
    return total


def fetch_subs(path, limit):
    req = urllib.request.Request(SUBS_URL, headers=UA)
    dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
    total = 0
    with urllib.request.urlopen(req, timeout=60) as resp, open(path, "w", encoding="utf-8") as out:
        tail = b""
        while total < limit:
            chunk = resp.read(1 << 16)
            if not chunk:
                break
            data = tail + dec.decompress(chunk)
            cut = data.rfind(b"\n") + 1
            tail, text = data[cut:], data[:cut].decode("utf-8", errors="ignore")
            out.write(text)
            total += count_letters(text)
    return total


def fetch_wiki(path, limit):
    """Вступи випадкових статей, по 20 за запит; на 429 чекаємо, а не довбемо."""
    total = 0
    params = {"action": "query", "format": "json", "generator": "random",
              "grnnamespace": "0", "grnlimit": "20", "prop": "extracts",
              "explaintext": "1", "exintro": "1", "exlimit": "20"}
    url = WIKI_API + "?" + urllib.parse.urlencode(params)
    pause, failures = 2.0, 0
    with open(path, "w", encoding="utf-8") as out:
        while total < limit:
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                    pages = json.load(r).get("query", {}).get("pages", {})
                failures = 0
            except Exception as e:
                failures += 1
                if failures > 6:
                    print(f"  wiki: зупинено після {failures} помилок поспіль ({e})", file=sys.stderr)
                    break
                wait = 30 * failures
                retry = getattr(e, "headers", None) and e.headers.get("Retry-After")
                if retry and retry.isdigit():
                    wait = max(wait, int(retry))
                print(f"  wiki: {e}; пауза {wait} с", file=sys.stderr)
                time.sleep(wait)
                continue
            for page in pages.values():
                text = page.get("extract", "")
                out.write(text + "\n")
                total += count_letters(text)
            time.sleep(pause)
    return total


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Завантажити мішаний український корпус")
    ap.add_argument("--out", default="corpus_texts")
    ap.add_argument("--brown", type=int, default=3_000_000, help="літер із Brown-UK")
    ap.add_argument("--subs", type=int, default=3_000_000, help="літер із субтитрів")
    ap.add_argument("--wiki", type=int, default=250_000, help="літер із Вікіпедії")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for name, fn, limit in (("brown", fetch_brown, args.brown),
                            ("subs", fetch_subs, args.subs),
                            ("wiki", fetch_wiki, args.wiki)):
        if limit <= 0:
            continue
        target = os.path.join(args.out, name + ".txt")
        print(f"{name}: завантаження...", flush=True)
        print(f"{name}: {fn(target, limit):,} літер -> {target}", flush=True)
