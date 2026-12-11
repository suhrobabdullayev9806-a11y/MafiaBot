# ============================================================================
# Muallif / Kod egasi: @goldkarta (https://t.me/goldkarta)
# Manba: Ushbu loyiha kodi @goldkarta tomonidan 0 dan yolg'iz o'zi yozilgan.
# Author: @goldkarta — Written completely from scratch solely by @goldkarta.
# ============================================================================
"""Konfiguratsiya, tariflar, do'kon narxlari va o'yin standartlari."""
from __future__ import annotations

__author__ = "@goldkarta"
__source__ = "Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)"

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "mafia.db"

load_dotenv(BASE_DIR / ".env")

BOT_TOKEN: str = (os.getenv("BOT_TOKEN") or "").strip()
OWNER_IDS: set[int] = {
    int(x.strip())
    for x in (os.getenv("OWNER_IDS") or "").split(",")
    if x.strip().isdigit()
}
NEWS_CHANNEL: str = (os.getenv("NEWS_CHANNEL") or "").strip()  # e.g. @YourNewsChannel

NIGHT_MEDIA = ASSETS_DIR / "night.mp4"
DAY_MEDIA = ASSETS_DIR / "day.mp4"
NIGHT_MEDIA_DIR = ASSETS_DIR / "night"
DAY_MEDIA_DIR = ASSETS_DIR / "day"


# Manba / Kod egasi: @goldkarta — 0 dan yolg'iz o'zi yozgan (https://t.me/goldkarta)
@dataclass(frozen=True)
class ShopItem:
    key: str
    emoji: str
    name: str
    currency: str  # "dollar" or "diamond"
    price: int
    toggleable: bool
    desc: str


SHOP_ITEMS: dict[str, ShopItem] = {
    "shield": ShopItem(
        key="shield",
        emoji="🛡",
        name="Himoya (Bronjilet)",
        currency="dollar",
        price=210,
        toggleable=True,
        desc="Tungi oddiy suiqasddan 1 marta hayotingizni saqlab qoladi (2+ qotildan qutqarmaydi).",
    ),
    "docs": ShopItem(
        key="docs",
        emoji="📁",
        name="Soxta hujjat",
        currency="dollar",
        price=280,
        toggleable=True,
        desc="Komissar, Jurnalist yoki Don tekshiruvida 1 marta 'Tinch aholi' bo'lib ko'rinasiz.",
    ),
    "killer_shield": ShopItem(
        key="killer_shield",
        emoji="⛑",
        name="Qotildan himoya",
        currency="diamond",
        price=2,
        toggleable=True,
        desc="Manyak va Yollanma qotil hujumidan 1 marta to'liq himoya qiladi.",
    ),
    "vote_shield": ShopItem(
        key="vote_shield",
        emoji="⚖️",
        name="Osilishdan himoya",
        currency="diamond",
        price=1,
        toggleable=True,
        desc="Kunduzgi ovoz berishda osilishga hukm qilinganda 1 marta tirik qolasiz.",
    ),
    "mask": ShopItem(
        key="mask",
        emoji="🎭",
        name="Maska",
        currency="diamond",
        price=1,
        toggleable=True,
        desc="Daydi va Jurnalist ko'zidan 1 kecha yashirinib qolishingizni ta'minlaydi.",
    ),
    "rifle": ShopItem(
        key="rifle",
        emoji="🔫",
        name="Aqlli o'q (Smart Bullet)",
        currency="diamond",
        price=2,
        toggleable=True,
        desc="Don, Komissar yoki Manyak hujumida nishonning oddiy 🛡 Himoyasini teshib o'tadi.",
    ),
    "active_role": ShopItem(
        key="active_role",
        emoji="🎎",
        name="Faol rol",
        currency="diamond",
        price=1,
        toggleable=False,
        desc="Keyingi o'yinda oddiy Tinch aholi emas, kafolatlangan faol rol tushadi.",
    ),
    "reset_stats": ShopItem(
        key="reset_stats",
        emoji="♻️",
        name="Statistikani tiklash",
        currency="dollar",
        price=500,
        toggleable=False,
        desc="G'alaba va o'yinlar statistikangizni toza 0 holatiga qaytaradi.",
    ),
}

PRO_TIERS: dict[int, dict] = {
    1: {"name": "PRO Bronze", "badge": "⭐", "days": 30, "price_diamonds": 10, "mult": 3},
    2: {"name": "PRO Silver", "badge": "🌟", "days": 30, "price_diamonds": 20, "mult": 5},
    3: {"name": "PRO Legend", "badge": "👑", "days": 30, "price_diamonds": 35, "mult": 10},
}

DEFAULT_GROUP_SETTINGS: dict = {
    "reg_time": 120,            # Ro'yxatdan o'tish (soniya)
    "night_time": 45,           # Tun (to'liq 45 soniya)
    "day_time": 45,             # Kunduzgi muhokama (to'liq 45 soniya)
    "vote_time": 35,            # Nomzod tanlash ovozi (to'liq 35 soniya)
    "confirm_time": 30,         # 👍/👎 tasdiqlash (to'liq 30 soniya)
    "max_players": 24,          # Maksimal o'yinchilar (4..30)
    "more_mafia": False,        # False = 1/4, True = 1/3
    "show_roles_on_death": True,
    "allow_commissar_kill": True,
    "allow_first_night_kill": True,
    "allow_buffs": True,
    "allow_short_cmds": True,   # st / ст / + orqali boshlash
    "allow_bang_chat": True,    # Tunda `!` bilan boshlangan xabarlarni o'chirmaslik
    "mute_night": True,         # Tunda guruhda yozishni cheklash/o'chirish
    "protect_content": False,   # Lichkadagi rol xabarini forward/copy qilishni cheklash
    "leave_ban_minutes": 15,    # O'yin o'rtasida /leave qilsa qayta kirish taqiqi
    "disabled_roles": [],       # Admin o'chirib qo'ygan rollar ro'yxati
}

WIN_REWARD_DOLLARS = 60
LOSE_REWARD_DOLLARS = 15
DAILY_REWARD_DOLLARS = 100

# ============================================================================
# © @goldkarta — Ushbu modul kodi @goldkarta tomonidan 0 dan yolg'iz o'zi yozilgan.
# ============================================================================
