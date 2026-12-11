# Mafia Bot (Clean Source)

> **Muallif / Kod egasi:** [@goldkarta](https://t.me/goldkarta) — ushbu bot kodi **0 dan yolg'iz o'zi yozgan**.

## O'rnatish va ishga tushirish

1. Python 3.11+ virtual muhit yarating va kutubxonalarni o'rnating:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. `.env.example` faylidan nusxa olib `.env` yarating va o'z ma'lumotlaringizni kiriting:
   ```bash
   cp .env.example .env
   nano .env
   ```
   - `BOT_TOKEN` — `@BotFather` dan olingan bot tokeni
   - `OWNER_IDS` — bot egasi Telegram ID raqami (vergul bilan bir nechta kiritish mumkin)
   - `NEWS_CHANNEL` — ixtiyoriy yangiliklar kanali (`@kanal`)
3. Botni ishga tushiring:
   ```bash
   python main.py
   ```

---
*© [@goldkarta](https://t.me/goldkarta) — 0 dan yolg'iz o'zi yozgan.*
