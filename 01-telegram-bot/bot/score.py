"""Filtriranje (jučerašnji videi), bodovanje i preporuke."""
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


def _text(v):
    tags = " ".join("#" + (h.get("name") or "") for h in v.get("hashtags") or [])
    return f"{v.get('text') or ''} {tags}".lower()


def classify(v, cfg):
    t = _text(v)
    hits = {k: sum(w in t for w in words) for k, words in cfg["types"].items()}
    best = max(hits, key=hits.get)
    return best if hits[best] else "other"


def yesterday_window(cfg, days=1):
    tz = ZoneInfo(cfg["timezone"])
    today = datetime.now(tz).replace(hour=0, minute=0, second=0, microsecond=0)
    return today - timedelta(days=days), today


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


def rank(items, cfg):
    seen, out = set(), []
    for days in (1, 2):  # ako nema dovoljno jučerašnjih, proširi na 48 h
        start, end = yesterday_window(cfg, days)
        for v in items:
            vid = v.get("id")
            ts = v.get("createTime")
            if not vid or vid in seen or not ts:
                continue
            created = datetime.fromtimestamp(int(ts), ZoneInfo(cfg["timezone"]))
            if not (start <= created < end):
                continue
            kw = [str(k) for k in cfg["relevance_keywords"]]
            if not any(k in _text(v) for k in kw):
                continue
            s = score(v, cfg)
            if s:
                seen.add(vid)
                s["window"] = days
                out.append(s)
        if len(out) >= cfg["top_n"]:
            break
    out.sort(key=lambda x: x["score"], reverse=True)
    return out[: cfg["top_n"]]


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
