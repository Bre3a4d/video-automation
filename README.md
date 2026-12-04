# Video Automation

Sustav koji svaki dan pronađe viralne "China haul / unboxing" TikTok videe, predloži koje rekreirati,
napiše skriptu za pravi profil, pripremi edit i pošalje gotove videe na review.

## Tijek (pipeline)

| Korak | Folder | Što se događa | Status |
|---|---|---|---|
| 1 | `01-telegram-bot/` | Svaki dan u 9:00 Telegram poruka s 15 najboljih videa od jučer + preporuka koja 3 rekreirati i za koji profil | ✅ v1 napravljen |
| 2 | `02-profili/` | Tvoji videi/reference za 3 profila (stil svakog profila) | ⏳ čeka tvoje foldere |
| 3 | `03-skripte/` | Ti kažeš koja 3 videa → ja pišem skriptu za odabrani profil | ⏳ čeka tvoje upute za hook/retention |
| 4 | `04-editiranje/` | Edit preko AI video editora (chat "AI video editor setup on Mac") + Google Drive klipovi + Pinterest reference | ⏳ |
| 5 | `05-gotovi-videi/` | Gotovi videi za tvoj review i objavu | ⏳ |

## Profili
- **hr-sve** – hrvatski, radiš sve tipove sadržaja
- **en-faceless** – engleski, bez lica: snimanje paketa + tekst/objašnjenje na ekranu
- **en-lice** – engleski, s licem: pričaš o najboljim sellerima

Cilj: što više affiliate prijava/kupnji (Kakobuy, Hipobuy…). Isti stil po profilu, mijenjaju se teme.
