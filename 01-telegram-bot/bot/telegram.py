import os
import requests


def send(text):
    token, chat = os.environ["TELEGRAM_BOT_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
    for chunk in [text[i:i + 4000] for i in range(0, len(text), 4000)]:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=30,
                          data={"chat_id": chat, "text": chunk, "parse_mode": "HTML",
                                "disable_web_page_preview": True})
        r.raise_for_status()
