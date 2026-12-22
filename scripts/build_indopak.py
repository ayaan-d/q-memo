"""Build data/indopak.json: the IndoPak spelling of every word, in the order of data/words.json.

Usage: python scripts/build_indopak.py   (needs the quran-indopak project next to this one)
Also puts right words.json: in 2:181, 8:6 and 13:37 the Arabic and the transliteration were one or two places off
the meaning, and 36:52 lacked a transliteration.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, WORDS = ROOT.parent / "quran-indopak", ROOT / "data" / "words.json"
SHIFTED = {(2, 181), (8, 6), (13, 37)}

raw = WORDS.read_text("utf8")
words = json.loads(raw)
assert json.dumps(words, ensure_ascii=False) == raw.rstrip("\n"), "words.json is formatted differently than expected"

indopak, uthmani, translit = {}, {}, {}
for s in range(1, 115):
    for a in json.loads((SRC / "app" / "data" / f"{s:03d}.json").read_text("utf8"))["a"]:
        items = [x for x in a["x"] if not isinstance(x, str)]          # strings are separate pause marks
        for w, x in enumerate(items, 1):
            indopak[s, a["n"], w] = "".join(r if isinstance(r, str) else r[1] for r in x[0])
            translit[s, a["n"], w] = x[2]
    for v in json.loads((SRC / "data" / "api" / f"{s:03d}.json").read_text("utf8"))["verses"]:
        for w, x in enumerate((x for x in v["words"] if x["char_type_name"] == "word"), 1):
            uthmani[s, v["verse_number"], w] = x["text_qpc_hafs"].strip()

keys = [(w["s"], w["a"], w["w"]) for w in words]
assert len(keys) == len(set(keys)) and set(keys) == set(indopak) == set(uthmani)
assert all(indopak.values())

wrong = [(w, "ar", uthmani[k]) for w, k in zip(words, keys) if w["ar"].strip() != uthmani[k]]
wrong += [(w, "tl", translit[k]) for w, k in zip(words, keys) if (w["tl"] or "").strip() != translit[k].strip()]
if wrong:
    assert {(w["s"], w["a"]) for w, _, _ in wrong} <= SHIFTED | {(36, 52)}
    for w, field, text in wrong: w[field] = text
    WORDS.write_text(json.dumps(words, ensure_ascii=False) + raw[len(raw.rstrip("\n")):], "utf8", newline="\n")

(ROOT / "data" / "indopak.json").write_text(
    json.dumps([indopak[k] for k in keys], ensure_ascii=False, separators=(",", ":")), "utf8", newline="\n")
print(f"{len(keys)} words written, {len(wrong)} corrections in words.json")
