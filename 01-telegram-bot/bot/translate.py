"""Prepoznavanje jezika i prijevod opisa – besplatno, bez ključa.
1) Google Translate (gtx) – sam prepozna jezik
2) rezerva: MyMemory (treba jezik izvornika, koji daje TikTok/Apify kao textLanguage)
"""
import time
import requests


def _google(text, target):
    r = requests.get("https://translate.googleapis.com/translate_a/single", timeout=15,
                     params={"client": "gtx", "sl": "auto", "tl": target, "dt": "t", "q": text})
    r.raise_for_status()
    d = r.json()
    return d[2], "".join(p[0] for p in d[0] if p[0])


def _mymemory(text, src, target):
    r = requests.get("https://api.mymemory.translated.net/get", timeout=15,
                     params={"q": text, "langpair": f"{src}|{target}"})
    r.raise_for_status()
    return src, r.json()["responseData"]["translatedText"]


def translate(text, target="en", src=None):
    """Vraća (jezik_izvornika, prijevod) ili (None, None) ako ništa ne uspije."""
    text = text[:450]
    for attempt in range(2):
        try:
            return _google(text, target)
        except Exception as e:
            print("Google prijevod nije uspio:", e)
            time.sleep(2)
    if src:
        try:
            return _mymemory(text, src, target)
        except Exception as e:
            print("MyMemory prijevod nije uspio:", e)
    return None, None
