"""Filtriranje (jučerašnji videi), bodovanje i preporuke."""
import math
import re
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


def _text(v):
    tags = " ".join("#" + (h.get("name") or "") for h in v.get("hashtags") or [])
    return f"{v.get('text') or ''} {tags}".lower()


_RX = {}


def has(t, words):
    """Broji riječi iz liste koje se pojavljuju kao cijele riječi (da 'men' ne pogodi 'women')."""
    key = tuple(words)
    if key not in _RX:
        _RX[key] = re.compile(r"(?<![\w#])#?(" + "|".join(re.escape(str(w).lower()) for w in words) + r")(?!\w)")
    return len(set(_RX[key].findall(t)))


def classify(v, cfg):
    t = _text(v)
    hits = {k: has(t, words) for k, words in cfg["types"].items()}
    best = max(hits, key=hits.get)
    return best if hits[best] else "other"


def score(v, cfg):
    views = v.get("playCount") or 0
    likes, comments = v.get("diggCount") or 0, v.get("commentCount") or 0
    shares, saves = v.get("shareCount") or 0, int(v.get("collectCount") or 0)
    if views < 1000:
        return None
    er = (likes + comments * 2 + shares * 3 + saves * 3) / views
    # Spremanja i dijeljenja = "kupit ću ovo kasnije / pošalji prijatelju" -> jak affiliate signal
    buy_intent = (saves + shares) / views
    perf = math.log10(views) * 10 + min(er, 0.5) * 60 + min(buy_intent, 0.2) * 150
    vtype = classify(v, cfg)
    aff = cfg["affiliate_weight"][vtype]
    return {
        "url": v.get("webVideoUrl"),
        "author": (v.get("authorMeta") or {}).get("name", "?"),
        "text": (v.get("text") or "").replace("\n", " ")[:90],
        "views": views, "likes": likes, "shares": shares, "saves": saves, "comments": comments,
        "duration": (v.get("videoMeta") or {}).get("duration"),
        "type": vtype, "profile": cfg["profile_for_type"][vtype],
        "perf": perf, "score": perf * aff, "buy_intent": buy_intent, "er": er,
    }


def why_rejected(v, cfg):
    t = _text(v)
    if not has(t, cfg["agent_keywords"]):
        return "nema agenta"
    if not has(t, cfg["fashion_keywords"]):
        return "nije odjeća"
    if has(t, cfg["women_keywords"]):
        return "žensko"
    return None


def rank(items, cfg, now=None):
    now = now or time.time()
    oldest = now - cfg["hours_back"] * 3600
    seen, out, rejected = set(), [], {}
    for v in items:
        vid, ts = v.get("id"), v.get("createTime")
        if not vid or vid in seen or not ts or not (oldest <= int(ts) <= now):
            continue
        seen.add(vid)
        r = why_rejected(v, cfg)
        if r:
            rejected[r] = rejected.get(r, 0) + 1
            continue
        s = score(v, cfg)
        if s:
            if has(_text(v), cfg["men_keywords"]):
                s["score"] *= 1.15
            s["lang"] = v.get("textLanguage")
            s["full_text"] = (v.get("text") or "").replace("\n", " ")
            out.append(s)
    out.sort(key=lambda x: x["score"], reverse=True)
    print(f"Apify vratio {len(items)}; u zadnjih {cfg['hours_back']} h: {len(seen)}, prošlo {len(out)}, odbijeno {rejected}")
    return out[: cfg["top_n"]], {"in_window": len(seen), "rejected": rejected}


def recommend(top, cfg):
    """Po jedan najbolji za svaki profil, ostatak popuni najboljima ukupno."""
    picks, used = [], set()
    for prof in ("en-lice", "en-faceless", "hr-sve"):
        cand = [x for x in top if x["profile"] == prof and x["url"] not in used]
        if prof == "hr-sve":  # HR profil radi sve -> uzmi najbolji preostali
            cand = [x for x in top if x["url"] not in used]
        if cand:
            picks.append((cand[0], prof)); used.add(cand[0]["url"])
    for x in top:
        if len(picks) >= cfg["recommend_n"]:
            break
        if x["url"] not in used:
            picks.append((x, x["profile"])); used.add(x["url"])
    return picks[: cfg["recommend_n"]]
