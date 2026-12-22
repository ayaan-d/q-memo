# q-memo

Flashcards for learning Quran vocabulary, one word at a time.

- Random cards from all 77,429 words of the Quran: Arabic, transliteration, English meaning and reference (surah:ayah:word).
- Quiz mode: hide the Arabic or the English, tap to reveal, tap again for the next word.
- Normal or IndoPak script.
- By frequency (on at first): words the Quran repeats come up more often. Off: every different word has the same chance.
- One choice of words at a time:
  - Top 500 words: the most frequent words, not counting function words.
  - Skip function words: leaves out small grammar words such as and, from, in, not, he, this, who and was.
  - Only function words.
- 99 names of Allah: a list of its own. While it is on, the other choices are hidden.
- Dark and light themes.
- Keyboard: space or arrow keys (reveal / next), A (hide Arabic), E (hide English), I (IndoPak), F (by frequency), T (top 500), C (skip function words), O (only function words), N (names of Allah), D (theme).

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

`data/groups.json` says which words are the same written form and which are function words, and the top 500. The list of
function words is in `scripts/build_groups.py`; run it again after a change (`-v` shows them):

```
python scripts/build_groups.py
```

`data/names.json` holds the 99 names of Allah, written by `scripts/build_names.py`.

## Sources

- Words, meanings and transliterations: Quran.com.
- The list of the 99 names and its order: Al Adhan, https://api.aladhan.com/v1/asmaAlHusna (all 99 compared on 2026-12-21). The
  transliterations and meanings were written for this app and have not been reviewed by a scholar.
- The verse on a name's card is the first one in `data/words.json` where it refers to Allah. Names without a verse are
  not used for Allah in the Quran as a single word in that form.
