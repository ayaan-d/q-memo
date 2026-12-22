"""Build data/groups.json from data/words.json, for the switches that choose which words come up.

Usage: python scripts/build_groups.py   (add -v to list the function words)
Output: {"g": [group of each word, in the order of words.json], "common": [groups that are function words],
"top": [the 500 most frequent other groups]}
A group is one written form: the same letters and vowels, ignoring pause marks and recitation signs.
Function words are the small grammar words: from, in, and not, he, those who, this, if, when, was...
"""
import collections, json, re, sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

def order(s):                                    # shadda always before its vowel
    return re.sub("([\u064b-\u0650\u0670])\u0651", "\u0651\\1", s)

def form(s):
    s = s.translate({0x657: 0x64B, 0x65E: 0x64C, 0x656: 0x64D, 0x671: 0x627})        # other shapes of tanween, alif wasl
    s = re.sub("[\u0640\u0652\u0653\u06d6-\u06ed\\s]", "", s)                        # sukun, madd, pause and recitation signs
    return re.sub("^(.)\u0651", r"\1", order(s))                      # doubling caused by the word before

HE, HI = "هُ|هَا|هُمُ?|هُمَا|هُنَّ", "هِ|هَا|هِمُ?|هِمِ|هِمَا|هِنَّ"
YOU = "كَ|كِ|كُمُ?|كُمَا|كُنَّ|نَا"
BASE = [
    # prepositions, alone or with a pronoun
    f"مِن[َْ]?|مِن(?:{HE}|كَ|كِ|كُمُ?|كُنَّ)|مِنَّا|مِنِّيَ?|مِمَّا|مِمَّنِ?|مِمَّ",
    f"عَنِ?|عَن(?:{HE}|كَ|كُمُ?|كُنَّ)|عَنَّا|عَنِّي|عَمَّا|عَمَّنِ?|عَمَّ",
    f"فِي|فِي(?:{HI}|{YOU})|فِيَّ|فِيمَا|فِيمَ|فِيمَنِ?",
    f"(?:عَلَ|إِلَ)(?:ى|ىٰ)|(?:عَلَي|إِلَي)(?:{HI}|هُ|{YOU})|عَلَيَّ|إِلَيَّ",
    f"بِ(?:{HI}|{YOU})|بِي|بِمَا|بِمَنِ?|بِمَ|بِأَنَّ?|بِأَنَّ(?:{HE}|{YOU})|بِذَٰلِكَ|بِهَٰذَا|بِالَّ(?:ذِي|تِي|ذِينَ)",
    f"لَ(?:{HE}|{YOU})|لِيَ?|لِمَا|لِمَنِ?|لِمَ|لِأَنَّ?|لِكَيلَا|لِكَي|كَي|لِئَلَّا|لِلَّ(?:ذِي|تِي|ذِينَ)|لِذَٰلِكَ|لِهَٰذَا",
    "كَمَا|كَمَنِ?|كَالَّ(?:ذِي|تِي|ذِينَ)|كَأَنَّ?|كَأَنَّمَا|كَذَٰلِكِ?َ?|كَهَٰذَا",
    f"كَأَنَّ(?:{HE}|{YOU})|كَأَن",
    "لَدُنَّا|لَدُنِّي|لَدَا|بِأَن|لِأَن",
    f"مَعَ|مَعَ(?:{HE}|{YOU})|مَعِيَ?|حَتَّىٰ?|لَدَىٰ?|لَدُن|لَدَي(?:{HI}|{YOU})|لَدَيَّ",
    # particles: and, not, if, that, but, when...
    "مَا|لَا|لَمِ?|لَن|لَيسَ|لَيسُوا|لَيسَتِ?|لَستَ|لَستُمُ?|لَستُ|لَّا|إِلَّا|أَلَّا|أَلَا|أَلَم|كَلَّا|بَلِ?|بَلَىٰ?|نَعَم|لَمَّا|أَمَّا|إِمَّا|إِذمَا",
    "إِنِ?|إِنَّ|أَنِ?|أَنَّ|أَنَّمَا|إِنَّمَا|لَوِ?|لَولَا|لَومَا|لَئِنِ?|إِذِ?|إِذَا|إِذ[ًا]+|ثُمَّ|أَوِ?|أَمِ?|قَدِ?|لَقَدِ?|سَوفَ|لَٰكِنِ?|لَٰكِنَّ|لَيتَ|لَعَلَّ|هَلِ?|أَينَ|أَينَمَا|أَيَّانَ|أَنَّىٰ?|مَتَىٰ?|كَيفَ|كَم|حَيثُ|مَاذَا|كُلَّمَا|مَهمَا|أَلَن|أَلَّن|إِلَّم|أَفَإِين|أَمَّن|أَمَّاذَا|ثَمَّ|يَٰلَيتَ|إِي|يَا",
    f"(?:إِنَّ|أَنَّ|لَٰكِنَّ|لَعَلَّ|لَيتَ)(?:{HE}|{YOU})|إِنَّا|إِنِّيَ?|إِنَّنِي|أَنَّا|أَنِّيَ?|أَنَّنِي|لَٰكِنَّا|لَٰكِنِّي|لَعَلِّيَ?|لَيتَنِي",
    "يَٰأَيُّهَا|يَٰأَيَّتُهَا|أَيُّهَا|يَٰأَيُّهَ|أَيُّهَ",
    f"أَيُّ|أَيِّ|أَيَّ|بِأَيِّ|أَيُّ(?:{HE}|{YOU})|أَئِنَّا?|أَءِنَّا?|أَءِنَّكَ|أَءِذَا|أَئِذَا",
    # who, what, those who
    "مَنِ?|الَّذِي|الَّذِيَ|الَّتِيَ?|الَّذِينَ|الَّذَينِ|الَّذَانِ|الَّٰتِي|الَِّٰٔي|الَّٰٔي",
    # he, she, you, this, those
    "هُوَ|هِيَ|هُمُ?|هُمَا|هُنَّ|أَنَا|نَحنُ|أَنتَ|أَنتِ|أَنتُمُ?|أَنتُمَا",
    f"إِيَّا(?:{HE}|{YOU})|إِيَّٰيَ",
    "هَٰذَا|هَٰذِهِ|هَٰذَانِ|هَٰؤُلَاءِ|ذَٰلِكَ|ذَٰلِكِ|ذَٰلِكُمُ?|ذَٰلِكُمَا|ذَٰلِكُنَّ|ذَا|ذَٰنِكَ|تِلكَ|تِلكُمُ?|تِلكُمَا|أُولَٰئِكَ|أُولَٰئِكُم|أُولَاءِ|هُنَالِكَ|هَٰهُنَا",
    # to be
    "كَانَ|كَانُوا|كَانَتِ?|كَانَا|كَانَتَا|كُنَّا|كُنتُمُ?|كُنتَ|كُنتُ|كُنتِ|كُنَّ|[يتن]َكُونُ|[يتن]َكُونَ|[يتن]َكُنِ?|[يتن]َكُ|أَكُن|أَكُ|أَكُونَ|أَكُونُ|[يت]َكُونُوا|[يت]َكُونُونَ|يَكُونَا|يَكُنَّ|[يتن]َكُونَنَّ|كُنتُنَّ|لَستُنَّ|كُن|كُونُوا|كُونِي",
    "لِ[يت]َكُون(?:َ|ُوا|َا)",
]
NOT = {order(w) for w in ("أَبِي", "أَمِنَ", "لَعَنَّا")}    # "my father", "entrusts", "We cursed": look like prefix + grammar word
# in front: a question alif, and / so / then, the stressing "la-"
COMMON = re.compile("(?:[أء]َ)?(?:[وف]َ)?(?:لَ)?(?:" + "|".join(order(p) for p in BASE) + ")")

if __name__ == "__main__":
    words = json.loads((DATA / "words.json").read_text("utf8"))
    forms = [form(w["ar"]) for w in words]
    ids = {f: i for i, f in enumerate(dict.fromkeys(forms))}
    common = [i for f, i in ids.items() if COMMON.fullmatch(f) and f not in NOT]
    top = [ids[f] for f, _ in collections.Counter(forms).most_common() if ids[f] not in set(common)][:500]
    out = {"g": [ids[f] for f in forms], "common": common, "top": top}
    (DATA / "groups.json").write_text(json.dumps(out, separators=(",", ":")), "utf8", newline="\n")
    count, isc = collections.Counter(forms), set(common)
    print(f"{len(ids)} forms; {len(common)} are function words, {sum(count[f] for f, i in ids.items() if i in isc)} of {len(words)} words")
    if "-v" in sys.argv:
        sys.stdout.reconfigure(encoding="utf8")
        en = {}
        for f, w in zip(forms, words): en.setdefault(f, collections.Counter())[w["en"]] += 1
        for hit in (True, False):
            print("\nCOMMON" if hit else "\nKEPT, most frequent")
            print(" | ".join(f"{f} {n} {en[f].most_common(1)[0][0]}" for f, n in count.most_common() if (ids[f] in isc) == hit and (hit or n > 7)))
