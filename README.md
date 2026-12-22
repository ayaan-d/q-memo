# q-memo

Flashcards for learning Quran vocabulary, one word at a time.

- Random cards from all 77,429 words of the Quran: Arabic, transliteration, English meaning and reference (surah:ayah:word).
- Quiz mode: hide the Arabic or the English, tap to reveal, tap again for the next word.
- Normal or IndoPak script.
- By frequency (on at first): words the Quran repeats come up more often. Off: every different word has the same chance.
- Skip function words: leaves out small grammar words such as and, from, in, not, he, this, who and was.
- Dark and light themes.
- Keyboard: space or arrow keys (reveal / next), A (hide Arabic), E (hide English), I (IndoPak), F (by frequency), C (skip function words), D (theme).

## Run

```
python -m http.server 8000
```

Then open http://localhost:8000.

## Data

`data/words.json` holds the words. `data/indopak.json` holds their IndoPak spelling in the same order; it only displays correctly
with the font in `fonts/`. To rebuild it, with the quran-indopak project next to this one:

```
python scripts/build_indopak.py
```

`data/groups.json` says which words are the same written form and which forms are function words. The list of function
words is in `scripts/build_groups.py`; run it again after a change (`-v` shows what counts as common):

```
python scripts/build_groups.py
```
