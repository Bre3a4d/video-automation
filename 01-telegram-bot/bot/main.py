"""Dnevni izvještaj: 15 najboljih TikTok videa (muška roba + kineski agenti) iz zadnja 24 h + 3 preporuke.

  python bot/main.py              # stvarno slanje (provjerava je li 9 h u Zagrebu)
  python bot/main.py --force      # pošalji odmah
  python bot/main.py --dry-run --sample sample_data.json   # test bez API-ja, ispis u terminal
"""
import argparse, html, json, os, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from score import rank, recommend  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LABEL = {"tutorial": "📚 tutorial", "seller": "🏪 selleri", "unboxing": "📦 unboxing/haul",
         "finds": "🔎 finds", "other": "🎲 ostalo"}
PROFILE = {"hr-sve": "🇭🇷 HR profil", "en-faceless": "🎥 EN faceless", "en-lice": "🗣️ EN s licem"}
WHY = {
    "tutorial": "tutorial vodi gledatelja do prve narudžbe preko tvog linka – najviše registracija",
    "seller": "lista sellera = ljudi spremaju i vraćaju se po linkove",
    "unboxing": "unboxing pokazuje proizvod + QC, direktna želja za kupnjom",
    "finds": "brzi 'finds' imaju visoku dijeljivost, CTA na spreadsheet/link",
    "other": "dobre brojke, prilagodi temi haul/agent",
}


def env_load():
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            line = line.split("#", 1)[0].strip()
            if "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def k(n):
    return f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1e3:.0f}K" if n >= 1e3 else str(n)


def add_translations(top, cfg):
    from translate import translate
    keep = set(cfg["keep_languages"])
    for x in top:
        if not x["full_text"].strip():
            continue
        if x.get("lang") and x["lang"] in keep:
            continue
        lang, text = translate(x["full_text"], cfg["translate_to"], x.get("lang"))
        if lang and lang not in keep:
            x["lang"], x["translation"] = lang, text


def build(top, picks, day):
    e = html.escape
    out = [f"<b>🔥 Top {len(top)} muška roba × kineski agenti – zadnja 24 h ({day})</b>\n"]
    for i, x in enumerate(top, 1):
        out.append(f"{i}. <a href=\"{x['url']}\">@{e(x['author'])}</a> · {LABEL[x['type']]}\n"
                   f"   👁 {k(x['views'])} · ❤️ {k(x['likes'])} · 🔁 {k(x['shares'])} · 💾 {k(x['saves'])}"
                   f"{' · ⏱' + str(x['duration']) + 's' if x['duration'] else ''}\n"
                   f"   <i>{e(x['text'])}</i>")
    out.append("\n<b>🎯 Preporuka za rekreirati danas</b>")
    for x, prof in picks:
        n = top.index(x) + 1
        out.append(f"• <b>#{n} → {PROFILE[prof]}</b>: {WHY[x['type']]}. "
                   f"Spremanja+dijeljenja {x['buy_intent']*100:.1f}% pregleda.")
    out.append("\nOdgovori mi u Claudeu npr. <code>3 → en-lice, 7 → hr, 12 → faceless</code> i slažem skripte.")
    tr = [(n, x) for n, x in enumerate(top, 1) if x.get("translation")]
    if tr:
        out.append("\n<b>🌍 Prijevodi (videi koji nisu na EN/HR)</b>")
        for n, x in tr:
            out.append(f"#{n} [{e(x['lang'] or '?')}]: <i>{e(x['translation'][:300])}</i>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--sample")
    a = ap.parse_args()
    env_load()
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    now = datetime.now(ZoneInfo(cfg["timezone"]))
    if not (a.force or a.dry_run) and now.hour != cfg["send_hour"]:
        print(f"Nije {cfg['send_hour']} h u {cfg['timezone']} (sad {now:%H:%M}), preskačem.")
        return
    if a.sample:
        items = json.loads(Path(a.sample).read_text())
    else:
        from fetch import fetch_search
        try:
            items = fetch_search(cfg["search_queries"], cfg["results_per_query"], cfg["search_date_filter"],
                                 cfg["max_cost_usd_per_run"])
        except Exception as ex:
            err = getattr(getattr(ex, "response", None), "text", "") or str(ex)
            msg = f"⚠️ Apify nije vratio videe: {html.escape(err[:300])}\nNajčešće: potrošen mjesečni limit na apify.com → Billing."
            print(msg)
            if not a.dry_run:
                from telegram import send
                send(msg)
            sys.exit(1)
    top, stats = rank(items, cfg)
    if not top:
        msg = ("⚠️ Nijedan video nije prošao filtere.\n"
               f"Apify vratio: {len(items)} · iz zadnjih {cfg['hours_back']} h: {stats['in_window']} · "
               f"odbijeno: {stats['rejected']}\nPošalji ovu poruku Claudeu.")
    else:
        if not a.sample:
            add_translations(top, cfg)
        msg = build(top, recommend(top, cfg), now.strftime("%d.%m.%Y"))
    if a.dry_run:
        print(msg)
    else:
        from telegram import send
        send(msg)
        print("Poslano.")


if __name__ == "__main__":
    main()
