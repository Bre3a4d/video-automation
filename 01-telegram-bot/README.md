# 01 – Telegram bot (ideje za videe)

Svaki dan u **9:00 (Zagreb)** šalje u Telegram:
- **15 linkova** najboljih videa objavljenih **jučer** na #chinaside #haul #taobao #weidian #kakobuy #hipobuy #uniquefinds #v1cktur
- tip videa (tutorial / selleri / unboxing / finds) i brojke (pregledi, lajkovi, dijeljenja, spremanja)
- **3 preporuke** koje rekreirati i za koji profil

## Kako bira
1. Uzme videe s hashtagova (Apify TikTok Hashtag Scraper), zadrži samo one od jučer (ako ih je premalo – zadnjih 48 h).
2. Izbaci nerelevantne (#haul je općenit – mora spominjati Taobao/Weidian/agenta/Kinu…).
3. Bodovi = doseg (pregledi) + engagement + **spremanja i dijeljenja** (najjači znak namjere kupnje: "spremit ću link za kasnije").
4. Pomnoži s "affiliate težinom" tipa: tutorial 1.0 > unboxing 0.95 > selleri 0.9 > finds 0.8.
   Tutoriali ("kako naručiti s Kakobuya") vode do **registracije preko tvog linka** – to je glavni izvor affiliate zarade kod agenata.
5. Preporuke: po jedan za svaki profil (tutorial/selleri → EN s licem, unboxing/finds → EN faceless, najbolji preostali → HR).

Sve se podešava u `config.yaml` (hashtagovi, težine, sat, koji tip ide na koji profil).

## Postavljanje (jednom)
1. **Telegram bot**: u Telegramu otvori @BotFather → `/newbot` → dobiješ `TELEGRAM_BOT_TOKEN`.
   Pošalji svom botu bilo koju poruku, pa otvori `https://api.telegram.org/bot<TOKEN>/getUpdates` → `chat.id` je `TELEGRAM_CHAT_ID`.
2. **Apify** (izvor TikTok podataka): račun na apify.com → Settings → Integrations → `APIFY_TOKEN`.
   Trošak: ~800 videa dnevno; besplatni plan ($5/mj) je na granici, Starter plan je siguran.
3. **Automatsko pokretanje** – GitHub Actions (`.github/workflows/telegram-bot.yml`): repo na GitHubu →
   Settings → Secrets → Actions → dodaj 3 tokena. Gotovo, radi svaki dan i kad ti je Mac ugašen.

## Test lokalno
```bash
pip install -r requirements.txt
python bot/main.py --dry-run --sample sample_data.json   # izmišljeni podaci, samo ispis
cp .env.example .env   # ispuni tokene
python bot/main.py --force                              # stvarno slanje odmah
```
