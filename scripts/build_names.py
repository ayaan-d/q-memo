"""Build data/names.json: the 99 names of Allah, in the traditional order.

Usage: python scripts/build_names.py
Each name: {"ar": Arabic, "ip": the spelling the IndoPak font needs, "tl": transliteration, "en": meaning,
"ref": a verse that has it, if the Quran does}

Source of the list and its order: https://api.aladhan.com/v1/asmaAlHusna (Al Adhan), checked on 2026-12-21: the letters of all
99 are the same. The vowel marks follow the usual full spelling; the transliterations and meanings were written for this app.
The verses come from data/words.json.
"""
import json, re
from pathlib import Path
from build_groups import form, order

NAMES = """
الرَّحْمَٰنُ | ar-Raḥmān | The Most Gracious | الرَّحْمٰنُ
الرَّحِيمُ | ar-Raḥīm | The Most Merciful
الْمَلِكُ | al-Malik | The King
الْقُدُّوسُ | al-Quddūs | The Most Holy
السَّلَامُ | as-Salām | The Source of Peace | السَّلٰمُ
الْمُؤْمِنُ | al-Muʾmin | The Giver of Security
الْمُهَيْمِنُ | al-Muhaymin | The Guardian
الْعَزِيزُ | al-ʿAzīz | The Almighty
الْجَبَّارُ | al-Jabbār | The Compeller
الْمُتَكَبِّرُ | al-Mutakabbir | The Supreme
الْخَالِقُ | al-Khāliq | The Creator
الْبَارِئُ | al-Bāriʾ | The Originator
الْمُصَوِّرُ | al-Muṣawwir | The Fashioner
الْغَفَّارُ | al-Ghaffār | The Ever-Forgiving
الْقَهَّارُ | al-Qahhār | The Subduer
الْوَهَّابُ | al-Wahhāb | The Bestower
الرَّزَّاقُ | ar-Razzāq | The Provider
الْفَتَّاحُ | al-Fattāḥ | The Opener, the Judge
الْعَلِيمُ | al-ʿAlīm | The All-Knowing
الْقَابِضُ | al-Qābiḍ | The Withholder
الْبَاسِطُ | al-Bāsiṭ | The Extender
الْخَافِضُ | al-Khāfiḍ | The Abaser
الرَّافِعُ | ar-Rāfiʿ | The Exalter
الْمُعِزُّ | al-Muʿizz | The Giver of Honour
الْمُذِلُّ | al-Mudhill | The Giver of Dishonour
السَّمِيعُ | as-Samīʿ | The All-Hearing
الْبَصِيرُ | al-Baṣīr | The All-Seeing
الْحَكَمُ | al-Ḥakam | The Judge
الْعَدْلُ | al-ʿAdl | The Just
اللَّطِيفُ | al-Laṭīf | The Subtle, the Kind
الْخَبِيرُ | al-Khabīr | The All-Aware
الْحَلِيمُ | al-Ḥalīm | The Forbearing
الْعَظِيمُ | al-ʿAẓīm | The Magnificent
الْغَفُورُ | al-Ghafūr | The Most Forgiving
الشَّكُورُ | ash-Shakūr | The Most Appreciative
الْعَلِيُّ | al-ʿAlī | The Most High
الْكَبِيرُ | al-Kabīr | The Most Great
الْحَفِيظُ | al-Ḥafīẓ | The Preserver
الْمُقِيتُ | al-Muqīt | The Sustainer
الْحَسِيبُ | al-Ḥasīb | The Reckoner
الْجَلِيلُ | al-Jalīl | The Majestic
الْكَرِيمُ | al-Karīm | The Most Generous
الرَّقِيبُ | ar-Raqīb | The Watchful
الْمُجِيبُ | al-Mujīb | The Responsive
الْوَاسِعُ | al-Wāsiʿ | The All-Encompassing
الْحَكِيمُ | al-Ḥakīm | The All-Wise
الْوَدُودُ | al-Wadūd | The Most Loving
الْمَجِيدُ | al-Majīd | The Most Glorious
الْبَاعِثُ | al-Bāʿith | The Resurrector
الشَّهِيدُ | ash-Shahīd | The Witness
الْحَقُّ | al-Ḥaqq | The Truth
الْوَكِيلُ | al-Wakīl | The Trustee
الْقَوِيُّ | al-Qawī | The All-Strong
الْمَتِينُ | al-Matīn | The Firm
الْوَلِيُّ | al-Walī | The Protecting Friend
الْحَمِيدُ | al-Ḥamīd | The Praiseworthy
الْمُحْصِي | al-Muḥṣī | The One who counts all things
الْمُبْدِئُ | al-Mubdiʾ | The One who begins creation
الْمُعِيدُ | al-Muʿīd | The One who brings back
الْمُحْيِي | al-Muḥyī | The Giver of Life
الْمُمِيتُ | al-Mumīt | The Bringer of Death
الْحَيُّ | al-Ḥayy | The Ever-Living
الْقَيُّومُ | al-Qayyūm | The Self-Subsisting
الْوَاجِدُ | al-Wājid | The Finder
الْمَاجِدُ | al-Mājid | The Noble
الْوَاحِدُ | al-Wāḥid | The One
الْأَحَدُ | al-Aḥad | The Only One | الْاَحَدُ
الصَّمَدُ | aṣ-Ṣamad | The Eternal, needed by all
الْقَادِرُ | al-Qādir | The All-Able
الْمُقْتَدِرُ | al-Muqtadir | The All-Powerful
الْمُقَدِّمُ | al-Muqaddim | The One who brings forward
الْمُؤَخِّرُ | al-Muʾakhkhir | The One who puts back
الْأَوَّلُ | al-Awwal | The First | الْاَوَّلُ
الْآخِرُ | al-Ākhir | The Last | الْاٰخِرُ
الظَّاهِرُ | aẓ-Ẓāhir | The Manifest
الْبَاطِنُ | al-Bāṭin | The Hidden
الْوَالِي | al-Wālī | The Governor
الْمُتَعَالِي | al-Mutaʿālī | The Most Exalted
الْبَرُّ | al-Barr | The Source of Goodness
التَّوَّابُ | at-Tawwāb | The Accepter of Repentance
الْمُنْتَقِمُ | al-Muntaqim | The Avenger
الْعَفُوُّ | al-ʿAfuww | The Pardoner
الرَّءُوفُ | ar-Raʾūf | The Most Kind
مَالِكُ الْمُلْكِ | Mālik al-Mulk | Owner of all Sovereignty | مٰلِكُ الْمُلْكِ
ذُو الْجَلَالِ وَالْإِكْرَامِ | Dhū al-Jalāl wal-Ikrām | Lord of Majesty and Honour | ذُو الْجَلٰلِ وَالْاِكْرَامِ
الْمُقْسِطُ | al-Muqsiṭ | The Equitable
الْجَامِعُ | al-Jāmiʿ | The Gatherer
الْغَنِيُّ | al-Ghanī | The Self-Sufficient
الْمُغْنِي | al-Mughnī | The Enricher
الْمَانِعُ | al-Māniʿ | The Preventer
الضَّارُّ | aḍ-Ḍārr | The One who can bring harm
النَّافِعُ | an-Nāfiʿ | The One who brings benefit
النُّورُ | an-Nūr | The Light
الْهَادِي | al-Hādī | The Guide
الْبَدِيعُ | al-Badīʿ | The Incomparable Originator
الْبَاقِي | al-Bāqī | The Everlasting
الْوَارِثُ | al-Wārith | The Inheritor
الرَّشِيدُ | ar-Rashīd | The Guide to the Right Path
الصَّبُورُ | aṣ-Ṣabūr | The Most Patient
"""

def indopak(s):                                  # Farsi ya, and a sukun on a long ya or waw
    s = order(s)
    s = re.sub("\u0650\u064a(?![\u064b-\u0652])", "\u0650\u064a\u0652", s)
    s = re.sub("\u064f\u0648(?![\u064b-\u0652])", "\u064f\u0648\u0652", s)
    return s.replace("\u064a", "\u06cc")

# Where the names appear in the Quran as a word. Many of these words are also used for other things ("a great punishment"),
# so each use is chosen by its meaning: words.json writes "All-Mighty" for Allah and "mighty" for others. Where that doesn't
# settle it, the verses are listed.
USES = {
    "رحمان": "Gracious", "رحيم": "Merciful", "ملك": r"King$|Sovereign$", "قدوس": "Holy", "سلام": "Giver", "مؤمن": "Giver",
    "مهيمن": "the Guardian", "عزيز": "All-Mighty", "جبار": "Irresistible", "متكبر": "Supreme", "خالق": "Creator", "بارئ": "Inventor",
    "مصور": "Fashioner", "غفار": "Forgiv", "قهار": "Irresistible", "وهاب": "Bestower", "رزاق": "Provider", "فتاح": "Judge",
    "عليم": "All-Know|All-Aware", "سميع": "All-Hear", "بصير": "All-[Ss]e", "حكم": {(6, 114, 4)}, "لطيف": "Subtle", "خبير": "All-Aware",
    "حليم": "Forbearing", "عظيم": "Most Great", "غفور": "Forgiv", "شكور": "Appreciative", "علي": "Most High", "كبير": "Most Great",
    "حفيظ": "Guardian", "مقيت": "Keeper", "حسيب": "Reckoner|Accountant", "كريم": "Noble", "رقيب": "Watch|Observer", "مجيب": "Responsive",
    "واسع": "All-Encompassing", "حكيم": "All-Wise|Most Wise", "ودود": "Loving", "مجيد": {(11, 73, 14), (85, 15, 3)}, "شهيد": "Witness",
    "حق": {(6, 62, 6), (10, 30, 11), (10, 32, 4), (18, 44, 4), (20, 114, 4), (22, 6, 5), (22, 62, 5), (23, 116, 4), (24, 25, 10), (31, 30, 5)},
    "وكيل": {(3, 173, 17), (4, 81, 24), (4, 132, 10), (4, 171, 53), (6, 102, 16), (11, 12, 27), (12, 66, 24), (17, 65, 9), (28, 28, 15), (33, 3, 6),
             (33, 48, 12), (39, 62, 9), (73, 9, 9)},
    "قوي": "All-Strong", "متين": "the Strong", "ولي": r"Protect|\bGuardian|my protector", "حميد": "Praiseworthy", "محي": ".", "حي": "Ever-Living",
    "قيوم": "Sust|Subsist", "واحد": r"\bOne\b", "احد": {(112, 1, 4)}, "صمد": "Absolute", "قادر": "[Aa]ble", "مقتدر": "Able|Powerful",
    "اول": {(57, 3, 2)}, "اخر": {(57, 3, 3)}, "ظاهر": {(57, 3, 4)}, "باطن": {(57, 3, 5)}, "متعال": ".", "بر": "Most Kind", "تواب": "return|Return|epentance|Forgiving",
    "عفو": "Pardoning", "رءوف": "Kind", "مالك": {(3, 26, 3)}, "جامع": "gather", "غني": "[Ff]ree|ufficient", "نور": {(24, 35, 2)},
    "هادي": {(25, 31, 10)}, "هاد": "Guide", "بديع": "Originator",
}
def bare(s):                                     # the letters only
    s = form(s).replace("\u0670", "\u0627").replace("أ", "ا").replace("إ", "ا").replace("ى", "ي").replace("ءا", "ا")
    return re.sub("[\u064b-\u0651]", "", s)
def name_of(w):
    b = bare(w["ar"])
    for tail in ("", "ا"):                       # an ending -an is written with an alif
        for n, when in USES.items():
            if re.fullmatch(f"[وف]?(?:[بك]?(?:ال)?|لل|ل){n}{tail}", b):
                if (w["s"], w["a"], w["w"]) in when if isinstance(when, set) else re.search(when, w["en"]): return n

out = []
for line in NAMES.strip().splitlines():
    ar, tl, en, *ip = [x.strip() for x in line.split("|")]
    out.append({"ar": ar, "ip": order(ip[0]) if ip else indopak(ar), "tl": tl, "en": en})
if __name__ == "__main__":
    assert len(out) == 99 and len({x["ar"] for x in out}) == 99
    data = Path(__file__).resolve().parent.parent / "data"
    refs = {"مالك الملك": "3:26", "ذو الجلال والاكرام": "55:27"}
    for w in json.loads((data / "words.json").read_text("utf8")):
        n = name_of(w)
        if n and n != "مالك": refs.setdefault({"رحمان": "رحمن", "هاد": "هادي", "محي": "محيي", "متعال": "متعالي"}.get(n, n), f"{w['s']}:{w['a']}")
    for x in out:
        key = re.sub("[\u064b-\u0652\u0670]", "", x["ar"]).replace("آ", "ا").replace("أ", "ا").replace("إ", "ا")
        ref = refs.pop(key, None) or refs.pop(key.removeprefix("ال"), None)
        if ref: x["ref"] = ref
    assert not refs, refs
    path = data / "names.json"
    path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), "utf8", newline="\n")
    print(len(out), "names written,", sum("ref" in x for x in out), "with a verse")
